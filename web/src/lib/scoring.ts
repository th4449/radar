// The reviewers' scoring key. A copy of config/scoring.yaml, written by
// scripts/export_web_data.py. On the owner's word of December 2, 2026, scoring is a tool for
// reviewers: only the reviewers' pages import this file, and tests/public.test.ts holds that.

import data from "./scoring.json";
import type { ScoringInfo } from "./scorekey";

export const SCORING: ScoringInfo = data;
