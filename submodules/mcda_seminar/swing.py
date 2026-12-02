"""Gemeinsame Bausteine aller Swings: Übersichtskarte, Rangfolge per Drag & Drop und Punktevergabe.

Ein Swing wird über `set_id` identifiziert (z. B. "base_<hlo_id>" oder "meta_swing").
Die Punkte liegen in `st.session_state[points_key]` als {llo_id: int};
fehlt ein Eintrag, wurden noch keine Punkte vergeben („–“).
"""

import random
from functools import partial

import streamlit as st

_CSS = """
.reference,
.reveal,
.sortable,
.overview {
  font-family: var(--st-font);
  color: var(--st-text-color);
}
.reference {
  margin-bottom: 1.25rem;
}
.reference .caption {
  margin-bottom: 0.35rem;
  font-size: 0.875rem;
  opacity: 0.7;
}
.card.base {
  display: flex;
  align-items: stretch;
  gap: 0.75rem;
  padding: 0.5rem;
  border: 1px dashed var(--st-border-color);
  border-radius: var(--st-base-radius);
}
.card.base::before {
  content: "";
  min-width: 1.75rem;
}
.sortable {
  list-style: none;
  counter-reset: rank;
  margin: 0;
  padding: 0;
  font-family: var(--st-font);
  color: var(--st-text-color);
}
.sortable li {
  counter-increment: rank;
  display: flex;
  align-items: stretch;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
  padding: 0.5rem;
  border: 1px solid var(--st-border-color);
  border-radius: var(--st-base-radius);
  background: var(--st-secondary-background-color);
  cursor: grab;
  user-select: none;
}
.sortable li::before {
  content: counter(rank) ".";
  align-self: center;
  min-width: 1.75rem;
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--st-primary-color);
}
.sortable li.dragging {
  opacity: 0.4;
}
.swing {
  flex: 1;
  min-width: 0;
}
.swing .scroll {
  overflow-x: auto;
  overflow-y: hidden;
}
.swing table {
  width: 100%;
  border-collapse: collapse;
  background: var(--st-background-color);
}
.swing th,
.swing td {
  border: 1px solid var(--st-text-color);
  padding: 0.35rem 0.5rem;
  text-align: center;
  min-width: 5rem;
  hyphens: auto;
}
.swing thead th {
  font-weight: 700;
  font-style: italic;
  background: var(--st-secondary-background-color);
}
.swing .rowhead {
  width: 6rem;
  min-width: 6rem;
  text-align: left;
  font-style: italic;
  font-weight: 400;
}
.swing .best {
  background: #a0cf63;
  color: #111;
}
.swing .worst {
  background: #b0251a;
  color: #fff;
}
.swing .value {
  display: block;
  font-size: 1.1rem;
  font-weight: 700;
}
.swing .unit {
  font-size: 0.85rem;
}
.swing .arrow {
  font-size: 1.75rem;
  line-height: 1;
  color: #999;
}
.points {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 0.35rem;
  min-width: 5.5rem;
  padding: 0.25rem 0.5rem;
  border: 1px solid var(--st-text-color);
  background: var(--st-background-color);
}
.points span {
  font-size: 0.875rem;
  font-style: italic;
}
.points input {
  width: 4rem;
  padding: 0.3rem;
  border: 1px solid var(--st-border-color);
  border-radius: var(--st-base-radius);
  background: var(--st-secondary-background-color);
  color: var(--st-text-color);
  font: inherit;
  font-size: 1.1rem;
  font-weight: 700;
  text-align: center;
  user-select: text;
}
.points input::-webkit-outer-spin-button,
.points input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}
.points input {
  -moz-appearance: textfield;
}
.points input:disabled {
  border-color: transparent;
  background: transparent;
  opacity: 1;
}
.swing th .desc {
  display: block;
  font-size: 0.8rem;
  font-weight: 400;
}
.swing td.desc {
  font-size: 0.875rem;
  font-style: italic;
}
/* Noch nicht angeklickte Optionen blass, damit die Reihenfolge nicht suggestiv wirkt */
.sortable li .swing table {
  transition: filter 0.2s, opacity 0.2s;
}
.sortable li:not(.active) .swing table {
  filter: saturate(0.25);
  opacity: 0.5;
}
.reveal {
  margin-bottom: 1rem;
}
.reveal button {
  padding: 0.5rem 1rem;
  border: 1px solid var(--st-border-color);
  border-radius: var(--st-button-radius, var(--st-base-radius));
  background: var(--st-primary-color);
  color: #fff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}
.overview .card {
  display: flex;
  align-items: stretch;
  gap: 0.75rem;
}
"""

_JS_HELPERS = """
const el = (tag, className, text) => {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text !== undefined) node.textContent = text
  return node
}

const valueCell = (tag, className, value, unit) => {
  const cell = el(tag, className)
  cell.append(el("span", "value", value), el("span", "unit", unit))
  return cell
}

// Karte einer Swing-Option: Low-level objectives als Spalten, Zeilen Best/Worst Case.
// Das geswingte Low-level objective steht grün auf Best Case (Pfeil von Worst Case),
// alle übrigen rot auf Worst Case.
const scrollable = (table) => {
  const scroll = el("div", "scroll")
  // Scrollbereich nicht per Tab ansteuern, damit Tab direkt zum nächsten Punktefeld springt
  scroll.tabIndex = -1
  scroll.append(table)
  const wrapper = el("div", "swing")
  wrapper.append(scroll)
  return wrapper
}

const swingTable = (objectives, swingId) => {
  const table = el("table")
  const head = el("tr")
  head.append(el("th", "rowhead", "Low-level objective"))
  objectives.forEach((c) => {
    const th = el("th", "", c.name)
    // Beschreibung als Tooltip, damit die Karten kompakt bleiben
    if (c.description) th.title = c.description
    head.append(th)
  })
  const best = el("tr")
  best.append(el("th", "rowhead best", "Best case"))
  const worst = el("tr")
  worst.append(el("th", "rowhead worst", "Worst case"))
  objectives.forEach((c) => {
    if (c.id === swingId) {
      best.append(valueCell("td", "best", c.best, c.unit))
      worst.append(el("td", "arrow", "↑"))
    } else {
      best.append(el("td"))
      worst.append(valueCell("td", "worst", c.worst, c.unit))
    }
  })
  const thead = el("thead")
  thead.append(head)
  const tbody = el("tbody")
  tbody.append(best, worst)
  table.append(thead, tbody)
  return scrollable(table)
}

"""

_SORTABLE = st.components.v2.component(
    "mcda_seminar_sortable_list",
    html="""
<div class="reference" lang="en">
  <div class="caption">hypothetical worst alternative</div>
  <div class="card base"></div>
</div>
<div class="reveal"><button type="button">Show swing cards</button></div>
<ol class="sortable" lang="en" hidden></ol>
""",
    css=_CSS,
    js=_JS_HELPERS + """
// Punktefeld einer Karte; feste Punkte (Top-Karte, Worst alternative) sind nicht editierbar
const pointsBox = (id, fixed, setTriggerValue, setStateValue) => {
  const box = el("div", "points")
  const input = el("input")
  input.type = "number"
  input.min = 0
  input.max = 100
  input.step = 1
  input.dataset.id = id
  input.disabled = fixed
  input.placeholder = "–"
  // Tastendrücke nicht an die App weiterreichen – deren Tastenkürzel verschlucken sonst die Eingabe
  input.onkeydown = (e) => {
    e.stopPropagation()
    if (e.key === "Enter") input.blur()
  }
  // Klick nicht an die App weiterreichen – sie verhindert sonst, dass das Feld den Fokus erhält.
  // Die Karte währenddessen nicht ziehbar machen, damit man im Feld markieren kann.
  input.onpointerdown = (e) => {
    e.stopPropagation()
    const card = input.closest("li")
    if (card) {
      card.draggable = false
      activate(card, setStateValue)
    }
  }
  input.onkeypress = (e) => e.stopPropagation()
  input.onkeyup = (e) => e.stopPropagation()
  input.onchange = () => {
    // Leeres Feld = noch keine Punkte („–“)
    if (input.value !== "") {
      input.value = Math.min(100, Math.max(0, Math.round(Number(input.value) || 0)))
    }
    // Immer alle Felder senden: schnell aufeinanderfolgende Änderungen überschreiben sich sonst
    const all = {}
    input
      .getRootNode()
      .querySelectorAll(".sortable .points input:not(:disabled)")
      .forEach((field) => (all[field.dataset.id] = field.value === "" ? null : Number(field.value)))
    setTriggerValue("points", all)
  }
  box.append(el("span", "", "Points"), input)
  return box
}

// Option angeklickt: kräftige Farben. Als Zustand (nicht als Ereignis) senden, weil beim Ziehen
// direkt danach die neue Reihenfolge gesendet wird und ein Ereignis dabei verloren ginge.
const activate = (li, setStateValue) => {
  if (li.classList.contains("active")) return
  li.classList.add("active")
  const ids = [...li.parentElement.querySelectorAll("li.active")].map((node) => node.dataset.id)
  setStateValue("active", ids)
}

// Zuletzt aufgebaute Struktur je Instanz – Neuaufbau nur bei Änderung, damit der Fokus erhalten bleibt
const rendered = new WeakMap()

export default function (component) {
  const { data, parentElement, setStateValue, setTriggerValue } = component
  const list = parentElement.querySelector(".sortable")
  if (!list) return

  const objectives = data?.objectives ?? []
  const items = data?.items ?? []
  const signature = JSON.stringify([objectives, items])

  if (rendered.get(parentElement) !== signature) {
    rendered.set(parentElement, signature)
    // Worst alternative als feste Referenz über der Liste: alle Attribute auf Worst Case
    const base = parentElement.querySelector(".card.base")
    base?.replaceChildren(
      swingTable(objectives, null),
      pointsBox("base", true, setTriggerValue, setStateValue)
    )

    // Bereits aktive Karten beim Neuaufbau (z. B. nach dem Verschieben) aktiv lassen
    const wasActive = new Set([...list.querySelectorAll("li.active")].map((li) => li.dataset.id))
    list.replaceChildren(
      ...items.map((item, i) => {
        const li = el("li")
        li.draggable = true
        li.onpointerdown = () => {
          li.draggable = true
          activate(li, setStateValue)
        }
        li.dataset.id = item.id
        if (wasActive.has(item.id)) li.classList.add("active")
        li.append(
          swingTable(objectives, item.id),
          pointsBox(item.id, i === 0, setTriggerValue, setStateValue)
        )
        return li
      })
    )
  }

  // Optionen erst nach Klick auf den Button zeigen
  const reveal = parentElement.querySelector(".reveal")
  const revealed = Boolean(data?.revealed)
  reveal.hidden = revealed
  list.hidden = !revealed
  reveal.querySelector("button").onclick = () => {
    reveal.hidden = true
    list.hidden = false
    setTriggerValue("reveal", true)
  }
  const activeIds = new Set(data?.active ?? [])
  list.querySelectorAll("li").forEach((li) => {
    if (activeIds.has(li.dataset.id)) li.classList.add("active")
  })

  // Punkte von Python übernehmen, außer im gerade bearbeiteten Feld
  const active = parentElement.getRootNode().activeElement
  parentElement.querySelectorAll(".points input").forEach((input) => {
    const value = String(data?.points?.[input.dataset.id] ?? "")
    if (input !== active && input.value !== value) input.value = value
  })

  const order = () => [...list.children].map((li) => li.dataset.id)
  // Zieh-Zustand am Element speichern: Ein Rerun während des Ziehens (z. B. weil die Karte
  // gerade aktiviert wurde) ruft diese Funktion erneut auf und darf ihn nicht zurücksetzen.
  const drag = (list.dragState ??= { dragged: null, before: null })

  list.ondragstart = (e) => {
    // Safari kann einen Textknoten als Ziel liefern
    const target = e.target.nodeType === Node.TEXT_NODE ? e.target.parentElement : e.target
    drag.dragged = target.closest("li")
    if (!drag.dragged) return
    // Auch hier aktivieren: Safari meldet pointerdown auf ziehbaren Elementen nicht immer
    activate(drag.dragged, setStateValue)
    drag.before = order().join()
    drag.dragged.classList.add("dragging")
    e.dataTransfer.effectAllowed = "move"
  }
  list.ondragover = (e) => {
    if (!drag.dragged) return
    e.preventDefault()
    // Gezogenes Element vor das erste Element setzen, dessen Mitte unterhalb des Mauszeigers liegt
    const next = [...list.querySelectorAll("li:not(.dragging)")].find((li) => {
      const box = li.getBoundingClientRect()
      return e.clientY < box.top + box.height / 2
    })
    list.insertBefore(drag.dragged, next ?? null)
  }
  list.ondrop = (e) => e.preventDefault()
  list.ondragend = () => {
    if (!drag.dragged) return
    drag.dragged.classList.remove("dragging")
    drag.dragged = null
    if (order().join() !== drag.before) setTriggerValue("order", order())
  }
}
""",
)

_OVERVIEW = st.components.v2.component(
    "mcda_seminar_overview_card",
    html="""
<div class="overview" lang="en"><div class="card"></div></div>
""",
    css=_CSS,
    js=_JS_HELPERS + """
export default function (component) {
  const { data, parentElement } = component
  const card = parentElement.querySelector(".card")
  if (!card) return
  const objectives = data?.objectives ?? []

  const table = el("table")
  const head = el("tr")
  head.append(el("th", "rowhead", "Low-level objective"))
  objectives.forEach((c) => head.append(el("th", "", c.name)))
  const desc = el("tr")
  desc.append(el("th", "rowhead", "Description"))
  objectives.forEach((c) => desc.append(el("td", "desc", c.description || "")))
  const best = el("tr")
  best.append(el("th", "rowhead best", "Best case"))
  objectives.forEach((c) => best.append(valueCell("td", "best", c.best, c.unit)))
  const worst = el("tr")
  worst.append(el("th", "rowhead worst", "Worst case"))
  objectives.forEach((c) => worst.append(valueCell("td", "worst", c.worst, c.unit)))
  const thead = el("thead")
  thead.append(head)
  const tbody = el("tbody")
  tbody.append(desc, best, worst)
  table.append(thead, tbody)

  card.replaceChildren(scrollable(table))
}
""",
)


def valid_range(rng):
    """Worst und Best Case sind gesetzt und verschieden (sonst gibt es keine Verbesserung zu bewerten)."""
    rng = rng or {}
    return rng.get("min") is not None and rng.get("max") is not None and rng["min"] != rng["max"]


def missing_ranges(llos):
    """Namen der Low-level objectives ohne gültigen Worst/Best Case (fehlend oder gleich)."""
    ranges = st.session_state.get("ranges", {})
    return [llo["name"] for llo in llos if not valid_range(ranges.get(llo["id"]))]


def ranking(set_id, llos, shuffle=False):
    """Gespeicherte Rangfolge (IDs der Low-level objectives) – gelöschte Low-level objectives entfernt, neue hinten angehängt.

    Mit `shuffle` kommen neue Low-level objectives in zufälliger Reihenfolge dazu, damit die
    Startreihenfolge der Optionen nichts suggeriert.
    """
    ids = [llo["id"] for llo in llos]
    saved = [i for i in st.session_state.get("rankings", {}).get(set_id, []) if i in ids]
    new = [i for i in ids if i not in saved]
    if shuffle:
        random.shuffle(new)
    return saved + new


def _apply_ranking(set_id, order, points_key):
    """Rangfolge speichern; die automatischen 100 Punkte vergibt `_sync_top`."""
    # Struktur: {set_id: [llo_id, ...]} – wichtigstes Low-level objective zuerst
    rankings = st.session_state.setdefault("rankings", {})
    old = rankings.get(set_id)
    if old == order:
        return
    rankings[set_id] = order
    points = st.session_state.setdefault(points_key, {})
    if old and old[0] != order[0] and points.get(old[0]) == 100:
        # Bisher wichtigstes Low-level objective verliert die automatisch vergebenen 100 Punkte („–“)
        points.pop(old[0])


def _sync_top(set_id, points_key):
    """Die oberste Karte erhält 100 Punkte erst, wenn sie angeklickt bzw. gezogen wurde.

    So stehen in der zufälligen Startreihenfolge noch keine Punkte; erst die bewusste Wahl
    (Karte nach oben ziehen oder oben liegende Karte anklicken) vergibt die 100 Punkte.
    Gibt es nur eine Karte, gibt es nichts zu wählen: Sie erhält die 100 Punkte sofort.
    """
    order = st.session_state.rankings[set_id]
    top = order[0]
    points = st.session_state.setdefault(points_key, {})
    if len(order) == 1 or top in st.session_state.get("swing_active", {}).get(set_id, []):
        points[top] = 100
    else:
        # Nicht angeklickt heißt auch nie bepunktet (das Punktefeld aktiviert die Karte)
        points.pop(top, None)


def _on_reorder(set_id, key, points_key):
    order = st.session_state[key].get("order")
    if order:
        _apply_ranking(set_id, list(order), points_key)


def _on_points(set_id, key, points_key):
    changed = st.session_state[key].get("points") or {}
    top = st.session_state.rankings[set_id][0]
    points = st.session_state.setdefault(points_key, {})
    for cid, value in changed.items():
        if cid == top:
            continue
        if value is None:
            points.pop(cid, None)
        else:
            points[cid] = min(100, max(0, int(value)))


def _on_reveal(set_id):
    # Struktur: {set_id, ...} – Swings, deren Optionen bereits eingeblendet wurden
    st.session_state.setdefault("swing_revealed", set()).add(set_id)


def _on_active(set_id, key):
    # Struktur: {set_id: [llo_id, ...]} – bereits angeklickte Optionen (kräftige Farben)
    active = st.session_state.setdefault("swing_active", {})
    active[set_id] = list(st.session_state[key].get("active") or active.get(set_id, []))


def _objective_data(llos):
    ranges = st.session_state.get("ranges", {})
    return [
        {
            "id": llo["id"],
            "name": llo["name"],
            "unit": llo["unit"],
            "description": llo.get("description", ""),
            "worst": f"{ranges[llo['id']]['min']:g}",
            "best": f"{ranges[llo['id']]['max']:g}",
        }
        for llo in llos
    ]


def render_overview(set_id, llos):
    """Übersichtskarte: Best und Worst Case aller Low-level objectives des Swings gegenübergestellt."""
    _OVERVIEW(key=f"overview_{set_id}", data={"objectives": _objective_data(llos)})


def render(set_id, llos, points_key):
    """Swing-Optionen per Drag & Drop sortieren und auf denselben Karten bepunkten.

    Zuerst ist nur die Worst alternative zu sehen; die Karten erscheinen per Button und bleiben
    blass, bis man sie anklickt. Die oberste Karte hat 100 Punkte, sobald sie angeklickt bzw.
    nach oben gezogen wurde (bei nur einer Karte sofort); die Worst alternative hat immer 0.
    """
    _apply_ranking(set_id, ranking(set_id, llos, shuffle=True), points_key)
    _sync_top(set_id, points_key)
    order = st.session_state.rankings[set_id]
    points = st.session_state[points_key]

    items = [{"id": cid} for cid in order]

    key = f"swing_{set_id}"
    _SORTABLE(
        key=key,
        data={
            "items": items,
            "objectives": _objective_data(llos),
            "points": {"base": 0, **{cid: points[cid] for cid in order if cid in points}},
            "revealed": set_id in st.session_state.get("swing_revealed", set()),
            "active": st.session_state.get("swing_active", {}).get(set_id, []),
        },
        on_order_change=partial(_on_reorder, set_id, key, points_key),
        on_points_change=partial(_on_points, set_id, key, points_key),
        on_reveal_change=partial(_on_reveal, set_id),
        on_active_change=partial(_on_active, set_id, key),
    )

    # Nur bereits vergebene Punkte vergleichen („–“ auslassen)
    ranked_points = [points[cid] for cid in order if cid in points]
    if any(a < b for a, b in zip(ranked_points, ranked_points[1:])):
        st.warning("The points don't follow your ranking. Adjust the points or the ranking.")
