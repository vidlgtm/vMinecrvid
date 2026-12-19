import notebook from "../../../../Render.ipynb.json";
export async function POST(req: Request) {
  const raw = await req.text();
  if (raw.length > 1000000) return new Response(null, { status: 413 });
  const { story, settings } = JSON.parse(raw);
  const cells = structuredClone(notebook.cells);
  const encode = (obj: unknown) =>
    Buffer.from(JSON.stringify(obj)).toString("base64");
  cells[1].source.push(
    `\nimport base64,pathlib\npathlib.Path('story.json').write_bytes(base64.b64decode('${encode(story)}'))\npathlib.Path('settings.json').write_bytes(base64.b64decode('${encode(settings)}'))\n`,
  );
  return Response.json({ ...notebook, cells });
}
