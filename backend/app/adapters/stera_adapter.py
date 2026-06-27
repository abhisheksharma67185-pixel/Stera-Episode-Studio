import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import settings


SDK_RUNTIME_REQUIREMENTS = [
    'Python package "stera-sdk" importable by the backend runtime',
    'MediaPipe face detector assets available for FaceBlurrer(model="mediapipe")',
    'System ffmpeg binary on PATH, or imageio-ffmpeg installed for SDK rgb.mp4 export',
]


class SteraProcessingAdapter:
    """
    Boundary for Stera SDK processing.

    The real path uses SDK APIs verified from the package source:
    MCAPReader, FaceBlurrer, session.frames(), session.add_rgb_frame(),
    session.export(), and Evaluate(session).export().

    If the SDK/runtime dependency is unavailable, the adapter returns an
    explicit blocked report instead of pretending that a real episode was made.
    Tests can set PROCESSING_BACKEND=placeholder to keep fake MCAP fixtures
    deterministic without weakening the production integration path.
    """

    supported_extensions = {".mcap"}

    def validate_recording(self, recording_path: Path) -> None:
        if not recording_path.exists():
            raise FileNotFoundError("Recording file does not exist.")
        if not recording_path.is_file():
            raise ValueError("Recording path is not a file.")
        if recording_path.suffix.lower() not in self.supported_extensions:
            raise ValueError(f"Unsupported recording extension: {recording_path.suffix}")

    def inspect_recording_metadata(self, recording_path: Path) -> dict[str, Any]:
        self.validate_recording(recording_path)

        sdk = self._load_sdk()
        if sdk is not None:
            try:
                session = sdk["MCAPReader"](recording_path, check_format=False)
                summary = session._reader.summary()
                return {
                    "filename": recording_path.name,
                    "filepath": str(recording_path),
                    "size_bytes": recording_path.stat().st_size,
                    "duration_seconds": float(session.duration),
                    "streams": [
                        {"topic": topic, "message_count": count}
                        for topic, count in sorted(summary.get("topics", {}).items())
                    ],
                    "num_rgb_frames": int(session.num_rgb_frames),
                    "num_depth_frames": int(session.num_depth_frames),
                    "metadata_source": "stera_sdk",
                    "sdk_metadata_available": True,
                }
            except Exception as exc:
                metadata = self._filesystem_metadata(recording_path)
                metadata["sdk_metadata_error"] = str(exc)
                return metadata

        return self._filesystem_metadata(recording_path)

    def process_recording(
        self,
        recording_path: Path,
        episode_output_path: Path,
        report_output_path: Path,
    ) -> dict:
        self.validate_recording(recording_path)

        backend = settings.processing_backend.lower().strip()
        if backend == "placeholder":
            return self._write_blocked_outputs(
                recording_path,
                episode_output_path,
                report_output_path,
                reason="Placeholder processing backend is selected.",
            )

        sdk = self._load_sdk()
        if sdk is None:
            return self._write_blocked_outputs(
                recording_path,
                episode_output_path,
                report_output_path,
                reason='stera-sdk is not installed in the backend runtime.',
            )

        if self._ensure_ffmpeg_available() is None:
            return self._write_blocked_outputs(
                recording_path,
                episode_output_path,
                report_output_path,
                reason="ffmpeg is not installed or not available to the backend runtime.",
            )

        return self._process_with_sdk(
            sdk=sdk,
            recording_path=recording_path,
            episode_output_path=episode_output_path,
            report_output_path=report_output_path,
        )

    def _process_with_sdk(
        self,
        *,
        sdk: dict[str, Any],
        recording_path: Path,
        episode_output_path: Path,
        report_output_path: Path,
    ) -> dict:
        episode_dir = episode_output_path.parent
        report_dir = report_output_path.parent
        episode_dir.mkdir(parents=True, exist_ok=True)
        report_dir.mkdir(parents=True, exist_ok=True)

        session = sdk["MCAPReader"](recording_path, check_format=False)
        try:
            blurrer = sdk["FaceBlurrer"](model=settings.stera_face_blur_model)
        except Exception as exc:
            return self._write_blocked_outputs(
                recording_path,
                episode_output_path,
                report_output_path,
                reason=f"Face blurrer runtime is unavailable: {exc}",
            )

        frames_processed = 0
        faces_blurred = 0
        for frame in session.frames():
            boxes = blurrer.detect_boxes([frame])[0]
            blurred = blurrer.blur(frame)
            session.add_rgb_frame(frame.index, blurred)
            frames_processed += 1
            faces_blurred += int(len(boxes))

        quality_report_path = None
        export_mode = settings.stera_export_mode.lower().strip()
        if export_mode == "full":
            export_manifest = session.export(episode_dir)
            quality_report_path = report_dir / "quality_report.html"
            sdk["Evaluate"](session).export(quality_report_path)
        else:
            export_manifest = self._finalize_preview_video(session, episode_output_path)

        if not episode_output_path.exists():
            raise RuntimeError(
                f"Stera SDK export completed but did not create {episode_output_path.name}."
            )

        report_summary = {
            "frames_processed": frames_processed,
            "faces_blurred": faces_blurred,
            "warnings": [],
            "recording": self.inspect_recording_metadata(recording_path),
            "sdk_integration": {
                "status": "available",
                "face_blur_model": settings.stera_face_blur_model,
                "export_mode": export_mode,
                "quality_report_path": str(quality_report_path) if quality_report_path else None,
            },
            "export_manifest": export_manifest,
        }
        report_output_path.write_text(json.dumps(report_summary, indent=2), encoding="utf-8")
        return report_summary

    def _finalize_preview_video(self, session: Any, episode_output_path: Path) -> dict[str, list[str]]:
        writer = getattr(session, "_rgb_writer", None)
        tmp_path = getattr(session, "_rgb_writer_tmp_path", None)
        if writer is None or tmp_path is None:
            return {
                "saved": [],
                "skipped": ["rgb.mp4 (no streamed RGB frames available)"],
            }

        writer.close()
        shutil.move(str(tmp_path), str(episode_output_path))
        session._rgb_writer = None
        session._rgb_writer_tmp_path = None
        return {
            "saved": ["rgb.mp4"],
            "skipped": [
                "full SDK episode export skipped in preview mode",
                "quality_report.html skipped in preview mode",
            ],
        }

    def _write_blocked_outputs(
        self,
        recording_path: Path,
        episode_output_path: Path,
        report_output_path: Path,
        *,
        reason: str,
    ) -> dict:
        metadata = self.inspect_recording_metadata(recording_path)

        episode_output_path.parent.mkdir(parents=True, exist_ok=True)
        report_output_path.parent.mkdir(parents=True, exist_ok=True)
        episode_output_path.write_text(
            "SDK integration blocked.\n"
            f"{reason}\n"
            "No real processed episode video was generated.\n",
            encoding="utf-8",
        )

        report_summary = {
            "frames_processed": 0,
            "faces_blurred": 0,
            "warnings": [reason],
            "recording": metadata,
            "sdk_integration": {
                "status": "blocked",
                "reason": reason,
                "missing_information": SDK_RUNTIME_REQUIREMENTS,
                "runtime_requirements": SDK_RUNTIME_REQUIREMENTS,
            },
        }
        report_output_path.write_text(json.dumps(report_summary, indent=2), encoding="utf-8")
        return report_summary

    def _filesystem_metadata(self, recording_path: Path) -> dict[str, Any]:
        stat = recording_path.stat()
        return {
            "filename": recording_path.name,
            "filepath": str(recording_path),
            "size_bytes": stat.st_size,
            "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            "duration_seconds": None,
            "streams": [],
            "metadata_source": "filesystem",
            "sdk_metadata_available": False,
            "runtime_requirements": SDK_RUNTIME_REQUIREMENTS,
        }

    def _load_sdk(self) -> dict[str, Any] | None:
        try:
            from stera import Evaluate
            from stera.data import MCAPReader
            from stera.models import FaceBlurrer
        except ImportError:
            return None

        return {
            "Evaluate": Evaluate,
            "MCAPReader": MCAPReader,
            "FaceBlurrer": FaceBlurrer,
        }

    def _ensure_ffmpeg_available(self) -> str | None:
        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            return ffmpeg_path

        try:
            import imageio_ffmpeg
        except ImportError:
            return None

        ffmpeg_path = Path(imageio_ffmpeg.get_ffmpeg_exe())
        shim_dir = settings.backend_dir / ".ffmpeg-bin"
        shim_dir.mkdir(parents=True, exist_ok=True)
        shim_path = shim_dir / "ffmpeg"
        if not shim_path.exists():
            try:
                shim_path.symlink_to(ffmpeg_path)
            except OSError:
                shutil.copy2(ffmpeg_path, shim_path)
                shim_path.chmod(0o755)

        ffmpeg_dir = str(shim_dir)
        current_path = os.environ.get("PATH", "")
        if ffmpeg_dir not in current_path.split(os.pathsep):
            os.environ["PATH"] = f"{ffmpeg_dir}{os.pathsep}{current_path}"
        return str(shim_path)
