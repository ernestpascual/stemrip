class Stemrip < Formula
  desc "YouTube to 320 kbps MP3, MP4, and Demucs AI stem separator with local Web UI"
  homepage "https://github.com/ernestpascual/stemrip"
  # Uncomment and update url/sha256 after tagging a GitHub release (e.g. v0.1.0):
  url "https://github.com/ernestpascual/stemrip/archive/refs/tags/v0.1.0.tar.gz"
  sha256 "6bfe7a226478646f90174d26a71ad65496cc1690d982a1f45b3627146cbdb794"
  license "MIT"
  head "https://github.com/ernestpascual/stemrip.git", branch: "main"

  depends_on "ffmpeg"
  depends_on "python@3.12"
  depends_on "yt-dlp"

  def install
    libexec.install Dir["src/*"]
    (bin/"stemrip").write <<~EOS
      #!/bin/bash
      export PATH="#{Formula["ffmpeg"].opt_bin}:#{Formula["yt-dlp"].opt_bin}:$PATH"
      export PYTHONPATH="#{libexec}${PYTHONPATH:+:$PYTHONPATH}"
      exec "#{Formula["python@3.12"].opt_bin}/python3.12" -m stemrip "$@"
    EOS
    chmod 0755, bin/"stemrip"
  end

  service do
    run [opt_bin/"stemrip", "--ui", "--no-browser", "--port", "8765"]
    keep_alive true
    working_dir Dir.home
    environment_variables PATH: std_service_path_env
    log_path var/"log/stemrip.log"
    error_log_path var/"log/stemrip.log"
  end

  def caveats
    <<~EOS
      stemrip CLI and Studio Web UI are ready:
        stemrip "https://www.youtube.com/watch?v=VIDEO_ID"
        stemrip --ui

      To enable AI stem separation (--stems, --2-stems, --only vocals), run once:
        stemrip --install-stems

      To run the Studio Web UI continuously in the background at http://127.0.0.1:8765:
        brew services start stemrip
    EOS
  end

  test do
    assert_match "stemrip", shell_output("#{bin}/stemrip --version")
    assert_match "--ui", shell_output("#{bin}/stemrip --help")
  end
end
