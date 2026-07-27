import type { AppRecord, Report, HumanCheck, Correction } from "./types";
import records from "@/data/research_final.json";
import reportJson from "@/data/report.json";
import correctionsJson from "@/data/verification_log.json";
import humanJson from "@/data/human_check.json";

export const apps = records as unknown as AppRecord[];
export const report = reportJson as unknown as Report | null;
export const corrections = (correctionsJson ?? []) as unknown as Correction[];
export const humanCheck = humanJson as unknown as HumanCheck | null;
