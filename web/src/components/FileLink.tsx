// A link that opens a released file from the archive in a new tab. The archive checks the
// reader each time: anyone may open an agreement's released file, and nothing else.
import { useState } from "preact/hooks";
import { problem } from "../lib/format";
import { supabase } from "../lib/supabase";

/** How long a link to a released file works, in seconds. Long enough to start a large one. */
const FILE_LINK_SECONDS = 300;

export function FileLink({
  path,
  company,
  words = "Open the file",
}: {
  path: string;
  company: string;
  words?: string;
}) {
  const [error, setError] = useState("");

  async function open(event: Event) {
    event.preventDefault();
    setError("");
    // Opened before the wait, or the browser treats it as a pop-up and stops it.
    const tab = window.open("", "_blank");
    if (tab) tab.opener = null;
    const { data, error: failed } = await supabase.storage
      .from("archive")
      .createSignedUrl(path, FILE_LINK_SECONDS);
    if (failed || !data?.signedUrl) {
      tab?.close();
      setError(failed ? problem(failed) : "The file could not be opened.");
      return;
    }
    if (tab) tab.location.href = data.signedUrl;
    else window.location.assign(data.signedUrl);
  }

  return (
    <>
      <a href="#" onClick={open} aria-label={`${words} for ${company}`}>
        {words}
      </a>
      {error && <p class="warn">{error}</p>}
    </>
  );
}
