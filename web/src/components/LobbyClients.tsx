import { safeUrl } from "../lib/alerts";
import { lobbyLine, newLobbyClients, type LobbySet } from "../lib/context";
import { localDay } from "../lib/format";
import { configured } from "../lib/supabase";
import { useContextSet } from "../lib/useContextSet";

/** Data center, compute, power and cloud companies registered to lobby the Legislature. */
export default function LobbyClients({ title }: { title: string }) {
  const set = useContextSet<LobbySet>("lobby_clients");
  if (!configured || !set) return null;
  const regs = set.clients.reduce((n, c) => n + c.registrations, 0);
  const fresh = newLobbyClients(set.clients);
  const read = set.sources
    .map((s) => s.retrieved_at)
    .sort()
    .at(-1);
  const list = safeUrl(set.list_url);
  return (
    <section class="breaks">
      <h2>{title}</h2>
      <p class="lede">
        {set.clients.length} data center, compute, power and cloud companies
        hold {regs} lobby registrations in Texas for {set.year}. {fresh} were
        not on last year's list.
      </p>
      <p class="note">
        A registration says a company is paying someone to lobby at the Capitol.
        It never says where, or about what. The groups come from each company's
        name and are not checked against its filings. Lobbyists' names are left
        out.
      </p>
      <ol class="break-list">
        {set.clients.map((c) => (
          <li>
            <div class="break-head">
              <span>{c.client}</span>
            </div>
            <p class="note">{lobbyLine(c)}</p>
          </li>
        ))}
      </ol>
      <p class="note">
        From the Texas Ethics Commission's{" "}
        {list ? (
          <a href={list} rel="noopener noreferrer">
            {set.year} list of lobbyists by client
          </a>
        ) : (
          `${set.year} list of lobbyists by client`
        )}
        {read ? `, read ${localDay(read)}` : ""}.
      </p>
    </section>
  );
}
