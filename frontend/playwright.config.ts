import {defineConfig} from '@playwright/test';
import {existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';

const root=fileURLToPath(new URL('../',import.meta.url));
// Prefer repo virtualenv Python when PHOTO_TEST_PYTHON is unset so uvicorn is available.
const venvPython=process.platform==='win32'?join(root,'.venv','Scripts','python.exe'):join(root,'.venv','bin','python');
const defaultPython=process.env.PHOTO_TEST_PYTHON||(existsSync(venvPython)?venvPython:'python');
// Fixture generators need the same Python packages as the isolated server.
process.env.PHOTO_TEST_PYTHON=defaultPython;
// Python fixtures set PHOTO_DATA_DIR from /api/health. Keep inherited paths
// (including empty Windows environment variables) out of their test library.
for(const key of ['PHOTO_LIBRARY_CONFIG','PHOTO_MODELS_DIR','PHOTO_EXPORT_DIR'])delete process.env[key];
// A failed build can leave dist/ without the HTML page Playwright polls.
const buildIfMissing=existsSync(join(root,'frontend','dist','index.html'))?'':'npm run build && ';
// Windows can reuse process IDs from an earlier run whose fixture library remains.
const library=join(root,'.test-artifacts',`theme-browser-${process.pid}-${randomUUID()}`);

// Separate ports let independent spec groups run side by side.
const port=process.env.PHOTO_TEST_PORT||'4174';

export default defineConfig({
  testDir:'./tests',testMatch:['ui-polish.spec.mjs','recovery.spec.mjs','liquid-glass.spec.mjs','final-runtime.spec.mjs','vision-agent.spec.mjs','ai-studio.spec.mjs','similarity-analysis.spec.mjs','media-frames.spec.mjs','collage.spec.mjs','theme.spec.mjs','i18n.spec.mjs','rebuild.spec.mjs','signature.spec.mjs','local-access.spec.mjs','art.spec.mjs','workspace.spec.mjs','desktop-editor.spec.mjs','display-preview.spec.mjs','capabilities.spec.mjs','catalogs.spec.mjs','progressive.spec.mjs','recent.spec.mjs','viewer.spec.mjs','compare.spec.mjs','commands.spec.mjs','photo-order.spec.mjs','rule-collection.spec.mjs','album-list.spec.mjs','album-overview.spec.mjs','xmp-rating.spec.mjs','photo-flags.spec.mjs','annotations.spec.mjs','text-search.spec.mjs','facets.spec.mjs','query-scope.spec.mjs','tag-search.spec.mjs','face-spaces.spec.mjs','face-management.spec.mjs','face-ignore.spec.mjs','person-scope.spec.mjs','photo-activation.spec.mjs','import-faces.spec.mjs','composition.spec.mjs','split-worker.spec.mjs','split-ui.spec.mjs'],workers:1,
  outputDir:process.env.PHOTO_TEST_PORT?`../verification/theme-${port}`:'../verification/theme',
  use:{baseURL:`http://127.0.0.1:${port}`,channel:process.env.CI?undefined:'chrome',headless:true,serviceWorkers:'block',trace:'retain-on-failure'},
  webServer:{command:`${buildIfMissing}"${defaultPython}" -m uvicorn backend.app.main:app --host 127.0.0.1 --port ${port}`,cwd:root,
    env:{PHOTO_DATA_DIR:library,PHOTO_LIBRARY_CONFIG:join(library,'config.json'),PHOTO_MODELS_DIR:join(library,'models'),PHOTO_EXPORT_DIR:join(library,'exports'),PHOTO_AUTOLOAD_AI:'0'},
    url:`http://127.0.0.1:${port}`,reuseExistingServer:false},
});
