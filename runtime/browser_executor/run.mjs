#!/usr/bin/env node
import fs from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';

function parseArgs(argv) {
  const result = { sourceLinks: [], timeoutMs: 30000, environment: 'local' };
  for (let index = 0; index < argv.length; index += 1) {
    const key = argv[index];
    const value = argv[index + 1];
    if (key === '--source-link') {
      if (!value) throw new Error('--source-link requires a value');
      result.sourceLinks.push(value);
      index += 1;
    } else if (key === '--url') {
      result.url = value; index += 1;
    } else if (key === '--output') {
      result.output = value; index += 1;
    } else if (key === '--environment') {
      result.environment = value; index += 1;
    } else if (key === '--timeout-ms') {
      result.timeoutMs = Number(value); index += 1;
    } else if (key === '--journeys') {
      result.journeysFile = value; index += 1;
    } else if (key === '--help') {
      result.help = true;
    } else {
      throw new Error(`unknown argument: ${key}`);
    }
  }
  return result;
}

function assertSafe(args) {
  if (args.help) return;
  if (!['local', 'test', 'staging'].includes(args.environment)) {
    throw new Error('environment must be local, test, or staging');
  }
  if (!args.url || !args.output) throw new Error('--url and --output are required');
  if (!Number.isInteger(args.timeoutMs) || args.timeoutMs < 1000 || args.timeoutMs > 120000) {
    throw new Error('--timeout-ms must be an integer from 1000 to 120000');
  }
  const url = new URL(args.url);
  if (!['http:', 'https:'].includes(url.protocol)) throw new Error('only http and https URLs are allowed');
  if (args.environment === 'local' && !['127.0.0.1', 'localhost', '::1'].includes(url.hostname)) {
    throw new Error('local environment requires a loopback URL');
  }
  if (args.sourceLinks.length === 0) throw new Error('at least one --source-link is required');
}

async function loadJourneys(file) {
  if (!file) return [{ id: 'default', path: '/', actions: [] }];
  const data = JSON.parse(await fs.readFile(file, 'utf8'));
  if (!Array.isArray(data) || data.length === 0) throw new Error('journeys must be a non-empty JSON array');
  return data;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    console.log('Usage: node run.mjs --url URL --output DIR --environment local|test|staging --source-link PATH[:LINE] [--journeys FILE]');
    return 0;
  }
  assertSafe(args);
  const outputDir = path.resolve(args.output);
  await fs.mkdir(outputDir, { recursive: true });
  const journeys = await loadJourneys(args.journeysFile);
  const consoleErrors = [];
  const networkFailures = [];
  const responseFailures = [];
  const screenshots = [];
  const journeyResults = [];
  const tracePath = path.join(outputDir, 'trace.zip');
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();
  await context.tracing.start({ screenshots: true, snapshots: true, sources: true });
  const page = await context.newPage();
  page.on('console', (message) => {
    if (message.type() === 'error') consoleErrors.push({ text: message.text(), location: message.location() });
  });
  page.on('pageerror', (error) => consoleErrors.push({ text: error.message, kind: 'pageerror' }));
  page.on('requestfailed', (request) => networkFailures.push({ url: request.url(), method: request.method(), failure: request.failure() }));
  page.on('response', (response) => {
    if (response.status() >= 400) responseFailures.push({ url: response.url(), status: response.status() });
  });

  let accessibility = { violations: 0, details: [] };
  try {
    for (const journey of journeys) {
      const journeyId = String(journey.id || 'journey');
      const destination = new URL(String(journey.path || '/'), args.url).toString();
      await page.goto(destination, { waitUntil: 'networkidle', timeout: args.timeoutMs });
      for (const action of journey.actions || []) {
        if (action.type === 'click') await page.locator(action.selector).click({ timeout: args.timeoutMs });
        else if (action.type === 'fill') await page.locator(action.selector).fill(String(action.value ?? ''), { timeout: args.timeoutMs });
        else if (action.type === 'press') await page.locator(action.selector).press(String(action.key), { timeout: args.timeoutMs });
        else if (action.type === 'expect-text') await page.locator(action.selector).filter({ hasText: String(action.text) }).waitFor({ timeout: args.timeoutMs });
        else throw new Error(`unsupported journey action: ${action.type}`);
      }
      const screenshot = path.join(outputDir, `${journeyId}.png`);
      await page.screenshot({ path: screenshot, fullPage: true });
      screenshots.push(screenshot);
      const axe = await new AxeBuilder({ page }).analyze();
      accessibility.violations += axe.violations.length;
      accessibility.details.push(...axe.violations.map((item) => ({ id: item.id, impact: item.impact, help: item.help, nodes: item.nodes.length })));
      journeyResults.push({ id: journeyId, url: page.url(), title: await page.title(), screenshot });
    }
  } finally {
    await context.tracing.stop({ path: tracePath });
    await browser.close();
  }

  const report = {
    schema_version: 1,
    environment: args.environment,
    base_url: args.url,
    console_errors: consoleErrors,
    network_failures: [...networkFailures, ...responseFailures],
    screenshots,
    accessibility,
    source_links: args.sourceLinks,
    journeys: journeyResults,
    trace: tracePath,
    execution_performed: true,
    execution_authority: 'execution-fabric-test-adapter',
    production_allowed: false,
  };
  report.passed = consoleErrors.length === 0 && networkFailures.length === 0 && responseFailures.length === 0 && accessibility.violations === 0;
  await fs.writeFile(path.join(outputDir, 'browser-verification-report.json'), `${JSON.stringify(report, null, 2)}\n`, 'utf8');
  console.log(JSON.stringify({ passed: report.passed, report: path.join(outputDir, 'browser-verification-report.json') }));
  return report.passed ? 0 : 1;
}

main().then((code) => process.exit(code)).catch((error) => {
  console.error(JSON.stringify({ passed: false, error: error.message }));
  process.exit(2);
});
