/*
 * Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import { test } from "node:test";

const yaml = createRequire(import.meta.resolve("@heroiclands/package-build/package.json"))("yaml");
const load = (name) => yaml.parse(fs.readFileSync(`.gitea/workflows/${name}`, "utf8"));
const nightly = load("nightly.yml");
const ci = load("ci.yml");

test("the nightly workflow runs the font checks through the shared workflow", () => {
    assert.deepEqual(nightly.on.schedule, [{ cron: "55 8 * * *" }]);
    assert.deepEqual(nightly.on.pull_request.types, ["labeled", "synchronize"]);
    const job = nightly.jobs.nightly;
    assert.match(
        job.uses,
        /^HeroicLands\/\.github\/\.gitea\/workflows\/nightly-checks\.yml@[0-9a-f]{40}$/,
    );
    assert.match(job.if, /ci\/slow/);
    assert.match(job.if, /startsWith\(github\.event\.pull_request\.title, 'WIP:'\)/);
    const checks = JSON.parse(job.with.checks);
    assert.ok(checks.some((check) => check.command.includes("tools/check.py")));
    assert.match(job.with.setup, /\.\/build\.sh/);
    assert.deepEqual(Object.keys(job.secrets), ["RELEASE_BOT_TOKEN"]);
});

test("the pull-request job leaves out tools/check.py and keeps the UFO guards", () => {
    const steps = ci.jobs.fonts.steps;
    assert.ok(!steps.some((step) => String(step.run ?? "").includes("tools/check.py")));
    assert.ok(steps.some((step) => String(step.run ?? "").includes("./build.sh")));
    for (const guard of ["teng-chou/ufo_guard.py", "khelathi-zethu-glyphs/ufo_guard.py"])
        assert.ok(
            steps.some((step) => String(step.run ?? "").includes(guard)),
            guard,
        );
    const ids = new Set(steps.map((step) => step.id));
    for (const step of steps)
        for (const [, id] of String(step.if ?? "").matchAll(/steps\.(\w+)\.outcome/g))
            assert.ok(ids.has(id), `${step.name}: unknown step ${id}`);
});
