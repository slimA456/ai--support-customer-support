import {

    test,

    expect

} from '@playwright/test'


import type { Page } from '@playwright/test'


const USER = {

    id: 7,

    email: 'customer@example.com',

    role: 'customer'
}


const PROFILE = {

    customer_id: 12,

    name: 'Test Customer',

    email: USER.email
}


const CONVERSATION_ID =
    'd431c489-efc1-4d4d-bc62-19cd9873fb20'


const APPROVAL_ID =
    '86b981f8-7de9-4a1e-ab96-b055dd293e18'


const ORDERS = [

    {
        id: 5,
        customer_id: 12,
        product_name: 'Laptop',
        status: 'delivered'
    },

    {
        id: 4,
        customer_id: 12,
        product_name: 'Monitor',
        status: 'pending'
    }
]


async function mockBackend(page: Page) {

    const tickets = [

        {
            id: 10,
            order_id: 5,
            complaint: 'Damaged product received',
            status: 'open'
        }
    ]


    let decision: boolean | null = null


    await page.route('**/api/**', async route => {

        const request = route.request()

        const url = new URL(request.url())

        const path = url.pathname


        if (

            path === '/api/auth/login' &&

            request.method() === 'POST'
        ) {

            const body = request.postDataJSON()


            if (

                body.email !== USER.email ||

                body.password !== 'TestPassword123!'
            ) {

                return route.fulfill({

                    status: 401,

                    json: {
                        detail: 'Invalid email or password'
                    }
                })
            }


            return route.fulfill({

                json: {

                    access_token: 'browser-test-token',

                    token_type: 'bearer'
                }
            })
        }


        if (path === '/api/') {

            return route.fulfill({

                json: {

                    message: 'AI Customer Support is running'
                }
            })
        }


        if (

            request.headers()['authorization']

            !== 'Bearer browser-test-token'
        ) {

            return route.fulfill({

                status: 401,

                json: {
                    detail: 'Unauthorized'
                }
            })
        }


        if (path === '/api/auth/me') {

            return route.fulfill({

                json: USER
            })
        }


        if (path === '/api/profile/me') {

            return route.fulfill({

                json: PROFILE
            })
        }


        if (path === '/api/profile/orders') {

            const q =

                url.searchParams.get('q')?.toLowerCase()

                ?? ''


            const status =

                url.searchParams.get('status') ?? ''


            const items = ORDERS.filter(order =>

                order.product_name.toLowerCase().includes(q)

                &&

                (!status || order.status === status)
            )


            return route.fulfill({

                json: {

                    items,

                    limit: 20,

                    offset: 0,

                    has_more: false
                }
            })
        }


        if (path === '/api/profile/tickets') {

            return route.fulfill({

                json: {

                    items: tickets,

                    limit: 20,

                    offset: 0,

                    has_more: false
                }
            })
        }


        if (

            path === '/api/chat' &&

            request.method() === 'POST'
        ) {

            const body = request.postDataJSON()


            return route.fulfill({

                json: {

                    conversation_id: CONVERSATION_ID,

                    customer_message: body.message,

                    response: 'Please review your request.',

                    pending_approval: {

                        approval_id: APPROVAL_ID,

                        order_id: 5,

                        complaint: 'Damaged laptop',

                        status: 'pending',

                        confirmation_required: true
                    }
                }
            })
        }


        if (

            path === '/api/approvals/confirm' &&

            request.method() === 'POST'
        ) {

            const body = request.postDataJSON()


            if (

                body.conversation_id !== CONVERSATION_ID ||

                body.approval_id !== APPROVAL_ID ||

                typeof body.approved !== 'boolean'
            ) {

                return route.fulfill({

                    status: 422,

                    json: {
                        detail: 'Invalid approval request'
                    }
                })
            }


            const repeated = decision !== null


            if (!repeated) {

                decision = body.approved


                if (decision === true) {

                    tickets.push({

                        id: 42,

                        order_id: 5,

                        complaint: 'Damaged laptop',

                        status: 'open'
                    })
                }
            }


            if (decision === true) {

                return route.fulfill({

                    json: {

                        status: 'completed',

                        ticket_id: 42,

                        ticket_created: !repeated
                    }
                })
            }


            return route.fulfill({

                json: {

                    status: 'rejected',

                    ticket_created: false
                }
            })
        }


        if (
            request.method() === 'GET' &&
            /\/api\/conversations(?:\?.*)?$/.test(request.url())
        ) {

            return route.fulfill({

                json: {

                    items: [],

                    limit: 20,

                    offset: 0,

                    has_more: false
                }
            })
        }


        throw new Error(

            `Unexpected browser API request: ${request.method()} ${path}`
        )
    })
}


async function login(page: Page) {

    await page.goto('/login')


    await page.getByLabel('Email address').fill(

        USER.email
    )


    await page.getByLabel('Password', {

        exact: true

    }).fill('TestPassword123!')


    await page.getByRole('button', {

        name: 'Sign in'

    }).click()


    await expect(

        page.getByRole('heading', {

            name: 'Welcome back, Test Customer'
        })

    ).toBeVisible()
}


async function navigate(

    page: Page,

    name: string
) {

    await page.getByRole('navigation', {

        name: 'Main navigation'

    }).getByRole('link', {

        name

    }).click()
}


test.beforeEach(async ({ page }) => {

    await mockBackend(page)
})


test('protects private routes and supports login and logout', async ({ page }) => {

    await page.goto('/orders')


    await expect(page).toHaveURL(/\/login$/)


    await login(page)


    await expect(

        page.getByRole('main').getByText(USER.email, {
            exact: true
        })

    ).toBeVisible()


    await page.getByRole('button', {

        name: 'Log out'

    }).click()


    await expect(page).toHaveURL(/\/login$/)
})


test('displays and searches customer order history', async ({ page }) => {

    await login(page)


    await navigate(page, 'Orders')


    const table = page.getByRole('table')


    await expect(

        table.getByText('Laptop', {
            exact: true
        })

    ).toBeVisible()


    await expect(

        table.getByText('Monitor', {
            exact: true
        })

    ).toBeVisible()


    await page.getByRole('searchbox').fill('Laptop')


    await expect(

        table.getByText('Monitor', {
            exact: true
        })

    ).toHaveCount(0)


    await expect(

        table.getByText('Laptop', {
            exact: true
        })

    ).toBeVisible()
})


test('workspace pages do not overflow mobile viewports', async ({ page }) => {

    await login(page)


    const widths = [

        320,

        375,

        425,

        768
    ]


    for (const width of widths) {

        await page.setViewportSize({

            width,

            height: 900
        })


        await navigate(page, 'Orders')


        await expect(

            page.getByRole('heading', {

                name: 'My Orders'
            })

        ).toBeVisible()


        if (width < 768) {

            await expect(

                page.locator('article').getByText(

                    'Laptop',

                    { exact: true }
                )

            ).toBeVisible()

        } else {

            await expect(

                page.getByRole('table').getByText(

                    'Laptop',

                    { exact: true }
                )

            ).toBeVisible()
        }


        const orderDimensions = await page.evaluate(() => ({

            viewport: window.innerWidth,

            documentWidth: document.documentElement.scrollWidth,

            bodyWidth: document.body.scrollWidth
        }))


        expect(

            orderDimensions.documentWidth

        ).toBeLessThanOrEqual(

            orderDimensions.viewport + 1
        )


        expect(

            orderDimensions.bodyWidth

        ).toBeLessThanOrEqual(

            orderDimensions.viewport + 1
        )


        await navigate(page, 'Support Tickets')


        if (width < 768) {

            await expect(

                page.locator('article').getByText(

                    'Damaged product received',

                    { exact: true }
                )

            ).toBeVisible()

        } else {

            await expect(

                page.getByRole('table').getByText(

                    'Damaged product received',

                    { exact: true }
                )

            ).toBeVisible()
        }


        const ticketDimensions = await page.evaluate(() => ({

            viewport: window.innerWidth,

            documentWidth: document.documentElement.scrollWidth,

            bodyWidth: document.body.scrollWidth
        }))


        expect(

            ticketDimensions.documentWidth

        ).toBeLessThanOrEqual(

            ticketDimensions.viewport + 1
        )


        expect(

            ticketDimensions.bodyWidth

        ).toBeLessThanOrEqual(

            ticketDimensions.viewport + 1
        )
    }
})


test('approves an AI support ticket and refreshes ticket history', async ({ page }) => {

    await login(page)


    await navigate(page, 'Support Tickets')


    await expect(

        page.getByRole('table').getByText('#10', {

            exact: true
        })

    ).toBeVisible()


    await navigate(page, 'AI Assistant')


    await page.getByRole('textbox', {

        name: 'Chat message'

    }).fill('Create a support ticket for my damaged laptop')


    await page.getByRole('button', {

        name: 'Send message'

    }).click()


    await page.getByRole('button', {

        name: 'Approve ticket'

    }).click()


    await expect(

        page.getByText('Ticket ID: #42', {

            exact: true
        })

    ).toBeVisible()


    await navigate(page, 'Support Tickets')


    await expect(

        page.getByRole('table').getByText('#42', {

            exact: true
        })

    ).toBeVisible()


    await expect(

        page.getByRole('table').getByText(
            'Damaged laptop',
            {
                exact: true
            }
        )

    ).toBeVisible()
})


test('rejects an AI ticket without adding it to ticket history', async ({ page }) => {

    await login(page)


    await navigate(page, 'AI Assistant')


    await page.getByRole('textbox', {

        name: 'Chat message'

    }).fill('Create a support ticket for my damaged laptop')


    await page.getByRole('button', {

        name: 'Send message'

    }).click()


    await page.getByRole('button', {

        name: 'Reject',

        exact: true

    }).click()


    await expect(

        page.getByText(
            /request rejected.*no ticket was created/i
        )

    ).toBeVisible()


    await navigate(page, 'Support Tickets')


    const table = page.getByRole('table')


    await expect(

        table.getByText('#10', {

            exact: true
        })

    ).toBeVisible()


    await expect(

        table.getByText('#42', {

            exact: true
        })

    ).toHaveCount(0)
})


test('restores conversation after logout and login', async ({ page }) => {

    const conversationId =
        'c54e6912-8a42-4f17-aed1-9c51f814e237'

    const createdAt = '2026-12-22T12:00:00Z'

    const messages: Array<{

        id: number

        role: 'user' | 'assistant'

        content: string

        created_at: string

    }> = []

    const payloads: Array<{

        message: string

        conversation_id: string | null

    }> = []


    await page.route(

        /\/api\/conversations(?:\?.*)?$/,

        async route => {

            await route.fulfill({

                json: {

                    items: messages.length > 0
                        ? [{
                            conversation_id: conversationId,
                            created_at: createdAt,
                            last_message_at: createdAt
                        }]
                        : [],

                    limit: 20,

                    offset: 0,

                    has_more: false
                }
            })
        }
    )


    await page.route(

        /\/api\/conversations\/[^/]+\/messages(?:\?.*)?$/,

        async route => {

            expect(
                route.request().url()
            ).toContain(conversationId)

            await route.fulfill({

                json: {

                    conversation_id: conversationId,

                    items: messages,

                    has_more: false,

                    next_before_id: null
                }
            })
        }
    )


    await page.route(

        /\/api\/conversations\/[^/]+\/approvals(?:\?.*)?$/,

        async route => {

            await route.fulfill({

                json: {

                    items: [],

                    limit: 20,

                    offset: 0,

                    has_more: false
                }
            })
        }
    )


    await page.route('**/api/chat', async route => {

        const body = route.request().postDataJSON() as {

            message: string

            conversation_id: string | null
        }

        payloads.push(body)

        const reply = payloads.length === 1
            ? 'Your first saved assistant response'
            : 'Your conversation has continued'

        messages.push(

            {
                id: messages.length + 1,
                role: 'user',
                content: body.message,
                created_at: createdAt
            },

            {
                id: messages.length + 2,
                role: 'assistant',
                content: reply,
                created_at: createdAt
            }
        )

        await route.fulfill({

            json: {

                conversation_id: conversationId,

                customer_message: body.message,

                response: reply,

                pending_approval: null
            }
        })
    })


    await login(page)

    await navigate(page, 'AI Assistant')


    await page.getByRole('textbox', {

        name: 'Chat message'

    }).fill('Remember my customer support request')


    await page.getByRole('button', {

        name: 'Send message'

    }).click()


    await expect(

        page.getByText(
            'Your first saved assistant response',
            { exact: true }
        )

    ).toBeVisible()


    await expect(

        page.getByRole('button', {
            name: /Conversation c54e6912/
        })

    ).toBeVisible()


    await page.getByRole('button', {

        name: 'Log out'

    }).click()


    await expect(page).toHaveURL(/\/login$/)


    await login(page)

    await navigate(page, 'AI Assistant')


    await expect(

        page.getByText(
            'Remember my customer support request',
            { exact: true }
        )

    ).toBeVisible()


    await expect(

        page.getByText(
            'Your first saved assistant response',
            { exact: true }
        )

    ).toBeVisible()


    await page.getByRole('textbox', {

        name: 'Chat message'

    }).fill('Continue my previous request')


    await page.getByRole('button', {

        name: 'Send message'

    }).click()


    await expect(

        page.getByText(
            'Your conversation has continued',
            { exact: true }
        )

    ).toBeVisible()


    expect(payloads).toEqual([

        {
            message: 'Remember my customer support request',
            conversation_id: null
        },

        {
            message: 'Continue my previous request',
            conversation_id: conversationId
        }
    ])
})
