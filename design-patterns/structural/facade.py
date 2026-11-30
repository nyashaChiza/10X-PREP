from dataclasses import dataclass


# --- Subsystems (Do not modify these classes) ---
class VirusScanner:
    def scan(self, file_path: str) -> bool:
        print(f"[Scanner] Scanning {file_path}...")
        if "malware" in file_path.lower():
            return False
        return True


class CloudStorage:
    def __init__(self) -> None:
        self.uploaded_files: set[str] = set()

    def upload(self, file_path: str, bucket: str) -> str:
        url = f"https://example.com{bucket}/{file_path}"
        self.uploaded_files.add(url)
        print(f"[Storage] Uploaded -> {url}")
        return url

    def delete(self, url: str) -> None:
        self.uploaded_files.discard(url)
        print(f"[Storage] ROLLED BACK (deleted) -> {url}")


class VideoTranscoder:
    def transcode_to_hls(self, raw_url: str) -> str:
        print(f"[Transcoder] Converting {raw_url} to 1080p HLS...")
        if "corrupt" in raw_url.lower():
            raise RuntimeError("Corrupt video stream detected during transcoding")
        return raw_url.replace(".mp4", "/master.m3u8")


class ContentModerator:
    def check_policy(self, title: str, stream_url: str) -> bool:
        print(f"[Moderator] Reviewing '{title}' ({stream_url})...")
        return "banned" not in title.lower()


class VideoRepository:
    def __init__(self) -> None:
        self.records: dict[str, dict] = {}

    def save_draft(self, video_id: str, title: str, raw_url: str) -> None:
        self.records[video_id] = {"title": title, "raw_url": raw_url, "status": "PROCESSING"}
        print(f"[DB] Saved draft {video_id} (status=PROCESSING)")

    def mark_published(self, video_id: str, stream_url: str) -> None:
        self.records[video_id]["stream_url"] = stream_url
        self.records[video_id]["status"] = "PUBLISHED"
        print(f"[DB] Updated {video_id} (status=PUBLISHED)")

    def mark_failed(self, video_id: str, reason: str) -> None:
        if video_id in self.records:
            self.records[video_id]["status"] = "FAILED"
            self.records[video_id]["error"] = reason
            print(f"[DB] Updated {video_id} (status=FAILED: {reason})")


# --- Result Object ---
@dataclass(frozen=True)
class PublishResult:
    video_id: str
    stream_url: str
    status: str


# --- TODO: Implement the Facade ---
class MediaPublishFacade:
    def __init__(
        self,
        scanner: VirusScanner | None = None,
        storage: CloudStorage | None = None,
        transcoder: VideoTranscoder | None = None,
        moderator: ContentModerator | None = None,
        repo: VideoRepository | None = None,
    ) -> None:
        # Store subsystems (allow dependency injection for testing, or create defaults)
        
        self.scanner = scanner or VirusScanner()
        self.storage = storage or CloudStorage()
        self.transcoder = transcoder or VideoTranscoder()
        self.repo = repo or VideoRepository()
        self.moderator = moderator or ContentModerator()


    def publish_video(self, video_id: str, title: str, file_path: str) -> PublishResult:
        """
        Orchestrate the full publishing workflow:
        1. Scan file_path for viruses -> raise ValueError("Virus detected") if unsafe.
        2. Upload raw file to bucket="raw-uploads" -> get raw_url.
        3. Save draft in repo (status="PROCESSING").
        4. Transcode raw_url to HLS -> get stream_url.
        5. Run ContentModerator.check_policy(title, stream_url) -> raise ValueError("Policy violation") if False.
        6. Mark video as PUBLISHED in repo and return PublishResult(video_id, stream_url, "PUBLISHED").

        CRITICAL ROLLBACK REQUIREMENT:
        - If Step 4 (transcoding) or Step 5 (moderation) fails:
          * Delete the uploaded raw_url from CloudStorage so no orphan file remains!
          * Call repo.mark_failed(video_id, reason)
          * Re-raise the original exception.
        """
        try:
            if self.scanner.scan(file_path):
                raw_url = self.storage.upload(file_path, bucket="raw-uploads")
                self.repo.save_draft(video_id = video_id, title=title, raw_url=raw_url)
                try:
                    stream_url = self.transcoder.transcode_to_hls(raw_url)
                except RuntimeError as e:
                    self.storage.delete(raw_url)
                    self.repo.mark_failed(video_id, str(e))
                    raise

                if self.moderator.check_policy(title, stream_url):
                    self.repo.mark_published(video_id, stream_url)

                    return PublishResult(video_id=video_id, stream_url=stream_url, status="PUBLISHED")
                else:
                    self.storage.delete(raw_url)
                    self.repo.mark_failed(video_id, "Policy violation")
                    raise ValueError("Policy violation")

            else:
                self.storage.delete(file_path)
                raise ValueError("Virus detected")

        except Exception as e:
            raise e
        
# --- Test Scenarios (Do not modify) ---
if __name__ == "__main__":
    storage = CloudStorage()
    repo = VideoRepository()
    publisher = MediaPublishFacade(storage=storage, repo=repo)

    # 1. Happy path
    print("--- TEST 1: Valid Upload ---")
    res = publisher.publish_video("vid_001", "Mauritius Sunset 4K", "sunset.mp4")
    print("Result:", res)
    assert len(storage.uploaded_files) == 1
    assert repo.records["vid_001"]["status"] == "PUBLISHED"

    # 2. Virus detected (should fail immediately before upload or DB save)
    print("\n--- TEST 2: Malware File ---")
    try:
        publisher.publish_video("vid_002", "Free Software", "malware_setup.mp4")
    except ValueError as e:
        print("Caught expected error:", e)
    assert "vid_002" not in repo.records

    # 3. Corrupt video (should upload, save draft, fail transcode, then DELETE raw file & mark FAILED)
    print("\n--- TEST 3: Corrupt Video Rollback ---")
    try:
        publisher.publish_video("vid_003", "Broken Clip", "corrupt_clip.mp4")
    except RuntimeError as e:
        print("Caught expected error:", e)
    assert len(storage.uploaded_files) == 1  # Only vid_001 remains! vid_003 was rolled back
    assert repo.records["vid_003"]["status"] == "FAILED"

    # 4. Policy violation (should upload, transcode, fail moderation, then DELETE raw file & mark FAILED)
    print("\n--- TEST 4: Policy Violation Rollback ---")
    try:
        publisher.publish_video("vid_004", "Banned Topic Video", "secret.mp4")
    except ValueError as e:
        print("Caught expected error:", e)
    assert len(storage.uploaded_files) == 1  # vid_004 was rolled back too!
    assert repo.records["vid_004"]["status"] == "FAILED"

    print("\nAll assertions passed!")
