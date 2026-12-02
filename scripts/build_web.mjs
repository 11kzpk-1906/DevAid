import { cp, mkdir, rm } from "node:fs/promises";
import { resolve } from "node:path";

const projectRoot = resolve(import.meta.dirname, "..");
const sourceDirectory = resolve(projectRoot, "web");
const outputDirectory = resolve(projectRoot, "dist", "web");

await rm(outputDirectory, { recursive: true, force: true });
await mkdir(outputDirectory, { recursive: true });

for (const fileName of ["index.html", "styles.css", "app.js"]) {
  await cp(resolve(sourceDirectory, fileName), resolve(outputDirectory, fileName));
}

console.log(`Built browser tools in ${outputDirectory}`);
