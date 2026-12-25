import { randomInt, randomUUID } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { crc32 } from "node:zlib";
import { pathToFileURL } from "node:url";

function requireValue(condition, message) {
  if (!condition) throw new Error(message);
}

const hasText = (value) => typeof value === "string" && value.trim().length > 0;
const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));
const saveJson = (file, value) =>
  writeFileSync(file, JSON.stringify(value, null, 2) + "\n", {
    flag: "wx",
    mode: 0o600,
  });

// Preserve pixels, transparency and color rendering. Drop names, EXIF and render logs.
const signature = Buffer.from("89504e470d0a1a0a", "hex");
const keep = new Set([
  "IHDR",
  "PLTE",
  "IDAT",
  "IEND",
  "tRNS",
  "gAMA",
  "cHRM",
  "sRGB",
  "iCCP",
  "sBIT",
  "cICP",
  "mDCV",
  "cLLI",
]);

function readPng(file) {
  const data = readFileSync(file);
  requireValue(data.subarray(0, 8).equals(signature), "Expected PNG: " + file);
  const chunks = [signature];
  const format = [];
  let pixels = false;
  let complete = false;
  for (let offset = 8; offset + 12 <= data.length;) {
    const length = data.readUInt32BE(offset);
    const end = offset + 12 + length;
    const type = data.toString("ascii", offset + 4, offset + 8);
    requireValue(
      end <= data.length &&
        crc32(data.subarray(offset + 4, end - 4)) ===
          data.readUInt32BE(end - 4),
      "Invalid PNG chunk: " + file,
    );
    if (offset === 8)
      requireValue(type === "IHDR" && length === 13, "Missing PNG header");
    requireValue(type !== "acTL", "Use separate frames, not APNG");
    const chunk = data.subarray(offset, end);
    if (keep.has(type)) {
      chunks.push(chunk);
      if (!["IDAT", "PLTE", "tRNS"].includes(type)) format.push(chunk);
    }
    if (type === "IDAT") pixels = true;
    if (type === "IEND") {
      complete = true;
      break;
    }
    offset = end;
  }
  requireValue(complete && pixels, "Incomplete PNG: " + file);
  return { bytes: Buffer.concat(chunks), format: Buffer.concat(format) };
}

export function prepare(input, destination) {
  const spec = readJson(input);
  const load = (path) => readPng(resolve(dirname(input), path));
  const { brief, goal, protect, views, references = [] } = spec;
  requireValue(
    [brief, goal, protect].every(hasText),
    "Provide brief, goal and protect",
  );
  requireValue(
    Array.isArray(views) && views.length > 0,
    "Provide paired views",
  );
  const frames = views.map((view, i) => {
    requireValue(hasText(view.label), "Missing view label");
    const baseline = load(view.baseline);
    const candidate = load(view.candidate);
    requireValue(
      baseline.format.equals(candidate.format),
      "Different image format, size or color settings in view " + (i + 1),
    );
    return { baseline: baseline.bytes, candidate: candidate.bytes };
  });
  const refs = references.map((ref) => {
    requireValue(hasText(ref.label), "Explain the scope of each reference");
    return load(ref.path).bytes;
  });
  const orders = ["baseline", "candidate"];
  if (randomInt(2)) orders.reverse();
  mkdirSync(destination, { mode: 0o700 });
  const rounds = orders.map((A, index) => {
    const B = orders[1 - index];
    const id = randomUUID();
    const dir = join(destination, id);
    mkdirSync(dir, { mode: 0o700 });
    const save = (file, data) => {
      writeFileSync(join(dir, file), data, { flag: "wx", mode: 0o600 });
      return file;
    };
    const packet = {
      id,
      brief,
      goal,
      protect,
      references: refs.map((data, i) => ({
        label: references[i].label,
        file: save("R" + (i + 1) + ".png", data),
      })),
      views: frames.map((frame, i) => ({
        label: views[i].label,
        A: save("A" + (i + 1) + ".png", frame[A]),
        B: save("B" + (i + 1) + ".png", frame[B]),
      })),
    };
    saveJson(join(dir, "brief.json"), packet);
    return { id, A, B };
  });
  saveJson(join(destination, "key.json"), {
    rounds,
    views: views.length,
    identical: frames.every(({ baseline, candidate }) =>
      baseline.equals(candidate),
    ),
  });
  return rounds.map(({ id }) => resolve(destination, id));
}

function checkReport(report, count) {
  requireValue(
    ["A", "B", "tie", "neither", "unclear"].includes(report.choice),
    "Invalid choice",
  );
  requireValue(
    hasText(report.reason) && Array.isArray(report.issues),
    "Missing reason or issues",
  );
  for (const label of ["A", "B"]) {
    const assessment = report[label];
    requireValue(
      hasText(assessment?.evidence) &&
        ["pass", "fail", "unknown"].includes(assessment.protected),
      "Missing observation or protected criterion status for " + label,
    );
  }
  for (const issue of report.issues) {
    requireValue(
      ["A", "B", "both"].includes(issue.variant) &&
        ["blocker", "major", "minor"].includes(issue.severity),
      "Invalid issue label or severity",
    );
    requireValue(
      Number.isInteger(issue.view) && issue.view >= 1 && issue.view <= count,
      "Use a valid one-based view index",
    );
    requireValue(
      [issue.where, issue.observed, issue.recheck].every(hasText),
      "Incomplete issue",
    );
  }
  if (report.choice === "neither")
    requireValue(report.issues.length > 0, "Explain why neither qualifies");
}

export function resolveReports(key, reports) {
  const { rounds, views } = key;
  requireValue(
    rounds.length === 2 &&
      rounds[0].id !== rounds[1].id &&
      rounds[0].A !== rounds[1].A &&
      rounds.every((r) => [r.A, r.B].sort().join() === "baseline,candidate"),
    "Invalid review key",
  );
  requireValue(reports.length === 2, "Two reviews required");
  const ballots = rounds.map((round) => {
    const report = reports.find((r) => r.id === round.id);
    requireValue(report, "Missing, duplicate or unrelated review");
    checkReport(report, views);
    return {
      id: round.id,
      labels: { A: round.A, B: round.B },
      choice: ["A", "B"].includes(report.choice)
        ? round[report.choice]
        : report.choice,
      reason: report.reason,
      [round.A]: report.A,
      [round.B]: report.B,
      issues: report.issues.map((issue) => ({
        ...issue,
        variant: issue.variant === "both" ? "both" : round[issue.variant],
      })),
    };
  });
  const [first, second] = ballots;
  let decision = "inconclusive";
  if (first.choice === second.choice) {
    if (first.choice === "tie") decision = "tie";
    if (first.choice === "neither") decision = "rework";
    if (["baseline", "candidate"].includes(first.choice)) {
      const winner = first.choice;
      const blocked = ballots.some(
        (b) =>
          b[winner].protected !== "pass" ||
          b.issues.some(
            (i) =>
              i.severity !== "minor" && [winner, "both"].includes(i.variant),
          ),
      );
      if (!key.identical) decision = blocked ? "rework" : "prefer_" + winner;
    }
  }
  const feedback = { baseline: [], candidate: [] };
  for (const ballot of ballots) {
    for (const { variant, ...issue } of ballot.issues) {
      const targets =
        variant === "both" ? ["baseline", "candidate"] : [variant];
      for (const target of targets)
        feedback[target].push({ report: ballot.id, ...issue });
    }
  }
  return { decision, feedback, ballots };
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const [command, ...args] = process.argv.slice(2);
  if (command === "prepare" && args.length === 2)
    console.log(prepare(...args).join("\n"));
  else if (command === "resolve" && args.length === 3)
    console.log(
      JSON.stringify(
        resolveReports(readJson(args[0]), args.slice(1).map(readJson)),
        null,
        2,
      ),
    );
  else
    throw new Error(
      "Usage: prepare input.json new-directory | resolve key.json report1.json report2.json",
    );
}
