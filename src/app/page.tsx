"use client";
import { useState, useRef, useEffect } from "react";
import {
  Clapperboard,
  Layers,
  AudioLines,
  BookOpen,
  Check,
  ChevronDown,
  ArrowUpRight,
  Pencil,
  CloudCheck,
  Monitor,
  Smartphone,
  Download,
  Play,
  Pause,
  Maximize,
  Volume2,
  VolumeX,
  SlidersHorizontal,
  Plus,
  Film,
  Undo2,
  Redo2,
  Ellipsis,
  X,
  Trash2,
  Copy,
  ArrowLeft,
  ArrowRight,
  Shuffle,
  UserRound,
  Grid2X2,
  ExternalLink,
  Square,
  LoaderCircle,
} from "lucide-react";
import cat from "../../public/catalog.json";
import story from "../../story.json";
import settings from "../../settings.json";
const initial = { ...story, ...settings };
type Project = typeof initial;
type Shot = Project["scenes"][number];
const git = "https://github.com/vidlgtm/vMinecrvid";
const num = (n: number) => String(n).padStart(2, "0");
const time = (n: number) =>
  `${num(Math.floor(n / 60))}:${num(Math.floor(n % 60))}`;
const clip = (w: string) => `/clips/${cat.worlds.indexOf(w)}.mp4`;
const voiceName = (s: string) => s[3].toUpperCase() + s.slice(4);
const error = (s: Shot) => {
  const text = s.line.replace(/\[(laugh|chuckle|cough)\]/g, "");
  return (
    !/[a-z]/i.test(text) ||
    /[^\x20-\x7e]|\[|\]/.test(text) ||
    text.trim().split(/\s+/).length > 12 ||
    s.line.length > 100
  );
};
function saveBlob(blob: Blob, name: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
function Choice({
  value,
  values,
  onChange,
}: {
  value: string;
  values: string[];
  onChange: (v: string) => void;
}) {
  return (
    <div className="select">
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {values.map((v) => (
          <option key={v}>{v}</option>
        ))}
      </select>
      <ChevronDown size={15} />
    </div>
  );
}
function Logo() {
  return (
    <svg width="35" height="38" viewBox="0 0 36 38" aria-hidden>
      <path fill="#b4ff80" d="M18 1 35 10 18 19 1 10Z" />
      <path fill="#72e744" d="M1 10 18 19V37L1 28Z" />
      <path fill="#3eae40" d="M18 19 35 10V28L18 37Z" />
      <path
        fill="#102312"
        d="M6 16 10 18 13 26 16 21 18 22 18 27 14 32 11 30Z"
      />
      <path fill="#102312" d="M18 22 24 19 24 24 18 27Z" />
      <path fill="#73d94f" d="M10 6 18 10 26 6 30 8 18 15 6 8Z" />
    </svg>
  );
}
export default function Studio() {
  const [p, set] = useState<Project>(initial),
    [idx, idxSet] = useState(0),
    [past, history] = useState<Project[]>([]),
    [future, ahead] = useState<Project[]>([]),
    [panel, show] = useState(""),
    [ready, init] = useState(false),
    [saved, status] = useState("Saving…"),
    [editing, rename] = useState(false),
    [playing, playState] = useState(false),
    [pos, seek] = useState(0),
    [muted, mute] = useState(false),
    [listening, hear] = useState(""),
    [advanced, more] = useState(false),
    [busy, wait] = useState(false),
    [message, msg] = useState("");
  const player = useRef<HTMLVideoElement>(null),
    sound = useRef<HTMLAudioElement | null>(null),
    screen = useRef<HTMLDivElement>(null),
    resume = useRef(false),
    drag = useRef(-1),
    saveQueue = useRef(Promise.resolve());
  const scenes = p.scenes,
    s = scenes[idx],
    portrait = p.orientation === "portrait",
    invalid = scenes.findIndex(error);
  useEffect(() => {
    fetch("/api/draft")
      .then((r) => r.json())
      .then((d) => {
        if (
          d?.scenes?.length &&
          d.scenes.every(
            (v: Shot) =>
              cat.worlds.includes(v.world) && cat.voices.includes(v.voice),
          )
        )
          set(d);
      })
      .catch(() => status("Offline"))
      .finally(() => init(true));
  }, []);
  useEffect(() => {
    if (!ready) return;
    status("Saving…");
    let active = true;
    const timer = setTimeout(() => {
      saveQueue.current = saveQueue.current
        .then(async () => {
          const r = await fetch("/api/draft", {
            method: "PUT",
            body: JSON.stringify(p),
          });
          if (active) status(r.ok ? "Saved" : "Not saved");
        })
        .catch(() => {
          if (active) status("Offline");
        });
    }, 420);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [p, ready]);
  useEffect(() => {
    seek(0);
    if (resume.current) {
      resume.current = false;
      player.current?.play().catch(() => playState(false));
    } else playState(false);
  }, [idx, s.world]);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => {
      if (e.key === "Escape") show("");
    };
    window.addEventListener("keydown", esc);
    sound.current?.pause();
    hear("");
    if (panel) player.current?.pause();
    msg("");
    return () => window.removeEventListener("keydown", esc);
  }, [panel]);
  function update(change: Partial<Project>, i = idx) {
    history([...past.slice(-39), p]);
    ahead([]);
    set({ ...p, ...change });
    idxSet(i);
  }
  function edit(fields: Partial<Shot>) {
    update({
      scenes: scenes.map((v, i) => (i === idx ? { ...v, ...fields } : v)),
    });
  }
  function undo(back: boolean) {
    const a = back ? past : future,
      next = a.at(-1);
    if (!next) return;
    history(back ? past.slice(0, -1) : [...past, p]);
    ahead(back ? [...future, p] : future.slice(0, -1));
    set(next);
    idxSet(Math.min(idx, next.scenes.length - 1));
  }
  function move(from: number, to: number) {
    if (from < 0 || to < 0 || to >= scenes.length) return;
    const a = [...scenes];
    a.splice(to, 0, ...a.splice(from, 1));
    update({ scenes: a }, to);
    show("");
  }
  function insert(shot: Shot) {
    const a = [...scenes];
    a.splice(idx + 1, 0, shot);
    update({ scenes: a }, idx + 1);
    show("");
  }
  function listen(v: string) {
    sound.current?.pause();
    if (listening === v) {
      hear("");
      return;
    }
    player.current?.pause();
    const audio = (sound.current = new Audio(`/voices/${v}.wav`));
    audio.onended = () => hear("");
    hear(v);
    audio.play().catch(() => hear(""));
  }
  function jump(value: number) {
    const i = Math.min(scenes.length - 1, Math.floor(value / 3));
    resume.current = playing && i !== idx;
    idxSet(i);
    const t = value - i * 3;
    if (i === idx && player.current) {
      player.current.currentTime = t;
      seek(t);
    } else
      requestAnimationFrame(() => {
        if (player.current) player.current.currentTime = t;
      });
  }
  const payload = {
    story: { title: p.title, scenes },
    settings: { orientation: p.orientation, height: p.height, fps: p.fps },
  };
  async function notebook() {
    wait(true);
    try {
      const res = await fetch("/api/notebook", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw Error();
      saveBlob(await res.blob(), "vMinecrvid.ipynb");
      msg("Notebook downloaded. Upload it to Colab to continue.");
    } catch {
      msg("Download failed. Please try again.");
    } finally {
      wait(false);
    }
  }
  const tab = (name: string, icon: React.ReactNode) => (
    <button
      className={
        panel === name || (!panel && name === "Studio") ? "active" : ""
      }
      onClick={() => show(name === "Studio" ? "" : name)}
    >
      {icon}
      {name}
    </button>
  );
  const sample = (v: string) => (
    <button
      className="sample"
      title="Listen to voice"
      onClick={() => listen(v)}
    >
      {listening === v ? (
        <Square size={14} fill="currentColor" />
      ) : (
        <Play size={15} fill="currentColor" />
      )}
    </button>
  );
  const worlds = cat.worlds.slice(0, 3);
  if (!worlds.includes(s.world)) worlds[2] = s.world;
  return (
    <>
      <header>
        <div className="shell head">
          <div className="brand">
            <Logo />
            vMinecrvid
          </div>
          <nav>
            {tab("Studio", <Clapperboard />)}
            {tab("Templates", <Grid2X2 />)}
            {tab("Voices", <AudioLines />)}
          </nav>
          <div className="links">
            <button onClick={() => show("Guide")}>
              <BookOpen />
              Guide
            </button>
            <span />
            <a href={git} target="_blank" rel="noreferrer">
              <svg viewBox="0 0 24 24" fill="currentColor" stroke="none">
                <path d="M12 .7a11.5 11.5 0 0 0-3.64 22.41c.58.11.79-.24.79-.55v-2.14c-3.2.7-3.88-1.36-3.88-1.36-.53-1.34-1.29-1.7-1.29-1.7-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.2 1.77 1.2 1.03 1.76 2.7 1.25 3.36.96.11-.74.41-1.25.74-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.19-3.1-.12-.29-.51-1.47.11-3.06 0 0 .97-.31 3.16 1.18a10.97 10.97 0 0 1 5.76 0c2.19-1.49 3.15-1.18 3.15-1.18.63 1.59.24 2.77.12 3.06.74.81 1.19 1.84 1.19 3.1 0 4.43-2.69 5.39-5.25 5.68.41.36.78 1.06.78 2.14v3.15c0 .31.21.67.79.55A11.5 11.5 0 0 0 12 .7Z" />
              </svg>
              GitHub
              <ArrowUpRight size={13} />
            </a>
          </div>
        </div>
      </header>
      <main className="shell">
        <section className="toolbar">
          <div className="project">
            {editing ? (
              <input
                autoFocus
                value={p.title}
                maxLength={60}
                onChange={(e) => update({ title: e.target.value })}
                onBlur={() => {
                  if (!p.title.trim()) update({ title: "Untitled" });
                  rename(false);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter") e.currentTarget.blur();
                }}
              />
            ) : (
              <button className="title" onClick={() => rename(true)}>
                <h1>{p.title}</h1>
                <Pencil size={16} />
              </button>
            )}
            <small>
              <CloudCheck size={16} />
              {saved}
            </small>
          </div>
          <div className="tools">
            <div className="ratio">
              <button
                className={!portrait ? "chosen" : ""}
                onClick={() => update({ orientation: "landscape" })}
              >
                <Monitor />
                16:9
              </button>
              <button
                className={portrait ? "chosen" : ""}
                onClick={() => update({ orientation: "portrait" })}
              >
                <Smartphone />
                9:16
              </button>
            </div>
            <button className="secondary" onClick={() => show("Export")}>
              <Download />
              Export
            </button>
            <button className="primary" onClick={() => show("Render in Colab")}>
              <Clapperboard />
              Render in Colab
              <ArrowUpRight size={16} />
            </button>
          </div>
        </section>
        <div className="workspace">
          <div
            ref={screen}
            className={"screen " + (portrait ? "portrait" : "")}
          >
            <video
              key={idx + s.world}
              ref={player}
              playsInline
              preload="auto"
              muted={muted}
              src={clip(s.world)}
              onClick={() =>
                playing ? player.current?.pause() : player.current?.play()
              }
              onPlay={() => playState(true)}
              onPause={() => playState(false)}
              onTimeUpdate={(e) => seek(e.currentTarget.currentTime)}
              onEnded={() => {
                if (idx + 1 < scenes.length) {
                  resume.current = true;
                  idxSet(idx + 1);
                } else {
                  idxSet(0);
                  seek(0);
                  if (player.current) player.current.currentTime = 0;
                }
              }}
            />
            <div className="badge">
              <i />
              Template preview
            </div>
            <div className="controls">
              <button
                title={playing ? "Pause" : "Play scenes"}
                onClick={() =>
                  playing ? player.current?.pause() : player.current?.play()
                }
              >
                {playing ? <Pause fill="white" /> : <Play fill="white" />}
              </button>
              <span>
                {time(idx * 3 + pos)} <b>/</b> {time(scenes.length * 3)}
              </span>
              <input
                aria-label="Seek"
                type="range"
                min={0}
                max={scenes.length * 3}
                step={0.01}
                value={idx * 3 + pos}
                style={{
                  background: `linear-gradient(to right,var(--green) ${((idx * 3 + pos) / scenes.length / 3) * 100}%,#ffffff65 0)`,
                }}
                onChange={(e) => jump(+e.target.value)}
              />
              <button title="Volume" onClick={() => mute(!muted)}>
                {muted ? <VolumeX /> : <Volume2 />}
              </button>
              <button
                title="Fullscreen"
                onClick={() =>
                  document.fullscreenElement
                    ? document.exitFullscreen()
                    : screen.current?.requestFullscreen()
                }
              >
                <Maximize />
              </button>
            </div>
          </div>
          <aside className="box">
            <div className="bar">
              <h2>
                <SlidersHorizontal />
                Scene settings
              </h2>
              <span className="pill">Scene {num(idx + 1)}</span>
            </div>
            <div className="fields">
              <div>
                <div className="between">
                  <label>World</label>
                  <button className="text" onClick={() => show("Worlds")}>
                    View all <ArrowUpRight size={14} />
                  </button>
                </div>
                <div className="worlds">
                  {worlds.map((v) => (
                    <button
                      key={v}
                      onClick={() => edit({ world: v })}
                      className={v === s.world ? "selected" : ""}
                    >
                      <video
                        src={`/worlds/${cat.worlds.indexOf(v)}.mp4`}
                        muted
                        loop
                        playsInline
                        preload="auto"
                        onMouseEnter={(e) =>
                          void e.currentTarget.play().catch(() => {})
                        }
                        onMouseLeave={(e) => e.currentTarget.pause()}
                      />
                      {v === s.world && (
                        <i>
                          <Check size={11} strokeWidth={3} />
                        </i>
                      )}
                      <span>{v}</span>
                    </button>
                  ))}
                </div>
              </div>
              <div className="pair">
                <div>
                  <label>Action</label>
                  <Choice
                    value={s.action}
                    values={cat.actions}
                    onChange={(action) => edit({ action })}
                  />
                </div>
                <div>
                  <label>Camera</label>
                  <Choice
                    value={s.camera}
                    values={cat.cameras}
                    onChange={(camera) => edit({ camera })}
                  />
                </div>
              </div>
              <div>
                <div className="between">
                  <label>Dialogue</label>
                  <small className={error(s) ? "warn" : ""}>
                    {s.line.length}/100
                  </small>
                </div>
                <div className="script">
                  <textarea
                    value={s.line}
                    maxLength={100}
                    onChange={(e) => edit({ line: e.target.value })}
                  />
                  <button onClick={() => show("Audio tags")}>
                    <Plus size={13} /> Audio tag
                  </button>
                </div>
              </div>
              <div>
                <div className="between">
                  <label>Voice</label>
                  <button className="text" onClick={() => more(!advanced)}>
                    <UserRound size={13} />
                    Hero #{s.hero}
                    <ChevronDown size={13} />
                  </button>
                </div>
                <div className="voice">
                  <button className="pick" onClick={() => show("Voices")}>
                    <AudioLines />
                    {voiceName(s.voice)}
                    <span>US · {s.voice[1] === "m" ? "Male" : "Female"}</span>
                    <ChevronDown size={16} />
                  </button>
                  {sample(s.voice)}
                </div>
              </div>
              {advanced && (
                <div className="voice">
                  <input
                    type="number"
                    min={0}
                    max={9999}
                    value={s.hero}
                    onChange={(e) =>
                      edit({
                        hero: Math.max(
                          0,
                          Math.min(9999, Math.round(+e.target.value)),
                        ),
                      })
                    }
                  />
                  <button
                    onClick={() =>
                      edit({ hero: Math.floor(Math.random() * 10000) })
                    }
                  >
                    <Shuffle />
                    Randomize
                  </button>
                </div>
              )}
            </div>
          </aside>
        </div>
        <section className="timeline box">
          <div className="bar">
            <h2>
              <Film />
              Timeline <small>{scenes.length} scenes</small>
            </h2>
            <div className="tools">
              <button
                disabled={!past.length}
                title="Undo"
                onClick={() => undo(true)}
              >
                <Undo2 />
              </button>
              <button
                disabled={!future.length}
                title="Redo"
                onClick={() => undo(false)}
              >
                <Redo2 />
              </button>
              <span />
              <button
                className="secondary add"
                onClick={() => show("Add scene")}
              >
                <Plus />
                Add scene
              </button>
            </div>
          </div>
          <div className="track">
            {scenes.map((v, i) => (
              <div
                draggable
                key={i}
                onDragStart={() => (drag.current = i)}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => move(drag.current, i)}
                className={"shot " + (idx === i ? "selected" : "")}
              >
                <button onClick={() => idxSet(i)}>
                  <video src={clip(v.world)} muted playsInline preload="auto" />
                  <em>{num(i + 1)}</em>
                  <b>{v.world}</b>
                  <small>0:03</small>
                </button>
                <button
                  className="dots"
                  title="Scene options"
                  onClick={() => {
                    idxSet(i);
                    show("Scene options");
                  }}
                >
                  <Ellipsis size={16} />
                </button>
              </div>
            ))}
          </div>
        </section>
      </main>
      {panel && (
        <div className="overlay" onClick={() => show("")}>
          <section
            className={
              "modal box " +
              (["Templates", "Worlds", "Voices", "Add scene"].includes(panel)
                ? "wide"
                : "")
            }
            role="dialog"
            aria-label={panel}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="bar">
              <h2>
                <Layers />
                {panel}
              </h2>
              <button onClick={() => show("")}>
                <X />
              </button>
            </div>
            <div className="content">
              {["Templates", "Worlds", "Add scene"].includes(panel) && (
                <>
                  <p>
                    {panel === "Templates"
                      ? "Preview or download a sample. Apply replaces the selected scene."
                      : panel === "Worlds"
                        ? "Select a world for this scene."
                        : "Choose a template to insert after this scene."}
                  </p>
                  <div className="gallery">
                    {cat.shots.map((v, i) => (
                      <div key={v.world}>
                        <video
                          src={clip(v.world)}
                          controls
                          preload="auto"
                          playsInline
                        />
                        <strong>
                          {panel === "Templates" ? cat.titles[i] : v.world}
                        </strong>
                        <div className="between">
                          <button
                            className="text"
                            onClick={() => {
                              if (panel === "Add scene") insert(v);
                              else
                                edit(
                                  panel === "Worlds" ? { world: v.world } : v,
                                );
                              show("");
                            }}
                          >
                            {panel === "Templates"
                              ? "Apply template"
                              : "Select"}{" "}
                            <Check size={14} />
                          </button>
                          <a
                            href={clip(v.world)}
                            download={`${cat.titles[i]}.mp4`}
                            title="Download MP4"
                          >
                            <Download />
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                </>
              )}
              {panel === "Voices" && (
                <>
                  <p>
                    20 English voice references · Select a voice for scene{" "}
                    {num(idx + 1)}.
                  </p>
                  <div className="voices">
                    {cat.voices.map((v) => (
                      <div className="voice" key={v}>
                        <button
                          className="pick"
                          onClick={() => {
                            edit({ voice: v });
                            show("");
                          }}
                        >
                          <AudioLines />
                          {voiceName(v)}
                          <span>US · {v[1] === "m" ? "Male" : "Female"}</span>
                          {v === s.voice && <Check />}
                        </button>
                        {sample(v)}
                      </div>
                    ))}
                  </div>
                </>
              )}
              {panel === "Scene options" && (
                <>
                  <button disabled={!idx} onClick={() => move(idx, idx - 1)}>
                    <ArrowLeft />
                    Move left
                  </button>
                  <button
                    disabled={idx === scenes.length - 1}
                    onClick={() => move(idx, idx + 1)}
                  >
                    <ArrowRight />
                    Move right
                  </button>
                  <button onClick={() => insert({ ...s })}>
                    <Copy />
                    Duplicate
                  </button>
                  <button
                    disabled={scenes.length === 1}
                    onClick={() => {
                      update(
                        { scenes: scenes.filter((_, i) => idx !== i) },
                        Math.max(0, idx - 1),
                      );
                      show("");
                    }}
                  >
                    <Trash2 />
                    Delete scene
                  </button>
                </>
              )}
              {panel === "Audio tags" && (
                <>
                  <p>
                    Insert an expressive Chatterbox Turbo cue. Tags are
                    performed in the final render only.
                  </p>
                  {["[chuckle]", "[laugh]", "[cough]"].map((t) => (
                    <button
                      key={t}
                      disabled={s.line.length + t.length >= 100}
                      onClick={() => {
                        edit({ line: `${t} ${s.line}` });
                        show("");
                      }}
                    >
                      <Plus />
                      {t}
                    </button>
                  ))}
                </>
              )}
              {panel === "Guide" && (
                <>
                  <h3>1 · Build a story</h3>
                  <p>
                    Use Templates or add a scene, then drag clips to reorder.
                    Write up to 12 English words per scene. Keep the hero number
                    and voice consistent for a recurring speaker.
                  </p>
                  <h3>2 · Check the framing</h3>
                  <p>
                    The player shows three-second world samples, not your edits.
                    Portrait uses a center crop here. Production repositions the
                    camera and times each shot to its dialogue.
                  </p>
                  <h3>3 · Produce your movie</h3>
                  <p>
                    Choose Render in Colab. Upload the downloaded notebook to
                    Colab, select T4 GPU and run all cells. Availability and
                    session length depend on Google.
                  </p>
                  <a
                    className="text"
                    href={git + "/blob/main/README.md"}
                    target="_blank"
                  >
                    Arabic instructions <ExternalLink />
                  </a>
                </>
              )}
              {panel === "Export" && (
                <>
                  <p>
                    Download the project files for the repository. Replace both
                    files in the root folder.
                  </p>
                  {Object.entries(payload).map(([k, v]) => (
                    <button
                      className="secondary"
                      key={k}
                      onClick={() =>
                        saveBlob(
                          new Blob([JSON.stringify(v, null, 2)]),
                          k + ".json",
                        )
                      }
                    >
                      <Download />
                      {k}.json
                    </button>
                  ))}
                </>
              )}
              {panel === "Render in Colab" && (
                <>
                  <p>
                    {scenes.length} scenes ·{" "}
                    {portrait ? "9:16 vertical" : "16:9 horizontal"} ·
                    Chatterbox Turbo
                  </p>
                  <div className="pair">
                    <div>
                      <label>Resolution</label>
                      <Choice
                        values={["720", "1080"]}
                        value={String(p.height)}
                        onChange={(v) => update({ height: +v })}
                      />
                    </div>
                    <div>
                      <label>FPS</label>
                      <Choice
                        values={["24", "30"]}
                        value={String(p.fps)}
                        onChange={(v) => update({ fps: +v })}
                      />
                    </div>
                  </div>
                  <p>
                    Download your custom notebook, then open Colab and choose
                    File → Upload notebook. Select a T4 GPU runtime and run all
                    cells to download the final MP4.
                  </p>
                  {invalid !== -1 && (
                    <button
                      className="warn"
                      onClick={() => {
                        idxSet(invalid);
                        show("");
                      }}
                    >
                      Fix scene {invalid + 1}: use 1–12 English words and
                      supported tags.
                    </button>
                  )}
                  <button
                    className="primary"
                    disabled={busy || invalid !== -1}
                    onClick={notebook}
                  >
                    {busy ? <LoaderCircle /> : <Download />}Download notebook
                  </button>
                  {message && <p>{message}</p>}
                  <a
                    className="text"
                    target="_blank"
                    href="https://colab.research.google.com/"
                  >
                    Open Google Colab <ExternalLink />
                  </a>
                </>
              )}
            </div>
          </section>
        </div>
      )}
    </>
  );
}
