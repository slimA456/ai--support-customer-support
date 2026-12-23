import { defineConfig } from '@playwright/test'


export default defineConfig({

    testDir: './e2e',

    fullyParallel: false,

    workers: 1,

    timeout: 60_000,

    retries: 0,

    reporter: 'list',


    use: {

        baseURL: 'http://127.0.0.1:5176',

        browserName: 'chromium',

        headless: true,

        viewport: {

            width: 1440,

            height: 900
        },

        serviceWorkers: 'block',

        screenshot: 'only-on-failure',

        trace: 'retain-on-failure'
    },


    webServer: {

        command: 'npm.cmd run preview -- --host 127.0.0.1 --port 5176 --strictPort',

        url: 'http://127.0.0.1:5176',

        reuseExistingServer: false,

        timeout: 60_000
    }
})
