import {

    describe,

    expect,

    it

} from 'vitest'


import {

    render,

    screen,

    within,

    waitFor

} from '@testing-library/react'


import userEvent from '@testing-library/user-event'


import { MemoryRouter } from 'react-router'


import {

    QueryClient,

    QueryClientProvider

} from '@tanstack/react-query'


import {

    http,

    HttpResponse

} from 'msw/http'


import { useState } from 'react'


import { server } from './mocks/server'


import AuthProvider from '../features/auth/AuthProvider'

import { useAuth } from '../hooks/useAuth'


import CustomerHistoryPage from '../pages/CustomerHistoryPage'


import type {

    HistoryKind,

    Order

} from '../types/history'


const TEST_USER = {

    id: 7,

    email: 'customer@example.com',

    role: 'customer'
}


const TEST_ORDERS: Order[] = [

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
    },

    {
        id: 3,
        customer_id: 12,
        product_name: 'Keyboard',
        status: 'shipped'
    }
]


const TEST_TICKETS = [

    {
        id: 10,
        order_id: 5,
        complaint: 'Damaged product received',
        status: 'open'
    }
]


function mockAuthentication() {

    server.use(

        http.post(

            '/api/auth/login',

            () => HttpResponse.json({

                access_token: 'history-test-token',

                token_type: 'bearer'
            })
        ),


        http.get(

            '/api/auth/me',

            () => HttpResponse.json(TEST_USER)
        )
    )
}


function mockOrders(
    orders = TEST_ORDERS
) {

    server.use(

        http.get(

            '/api/profile/orders',

            ({ request }) => {

                const url = new URL(request.url)


                const limit = Number(
                    url.searchParams.get('limit') ?? 20
                )


                const offset = Number(
                    url.searchParams.get('offset') ?? 0
                )


                const q =
                    url.searchParams.get('q')?.toLowerCase()
                    ?? ''


                const status =
                    url.searchParams.get('status') ?? ''


                const filtered = orders.filter(order => {

                    const matchesSearch =
                        order.product_name
                            .toLowerCase()
                            .includes(q)


                    const matchesStatus =

                        !status || order.status === status


                    return matchesSearch && matchesStatus
                })


                return HttpResponse.json({

                    items: filtered.slice(

                        offset,

                        offset + limit
                    ),

                    limit,

                    offset,

                    has_more:

                        filtered.length > offset + limit
                })
            }
        )
    )
}


function mockTickets() {

    server.use(

        http.get(

            '/api/profile/tickets',

            () => HttpResponse.json({

                items: TEST_TICKETS,

                limit: 20,

                offset: 0,

                has_more: false
            })
        )
    )
}


function TestSession({

    kind

}: {

    kind: HistoryKind

}) {

    const { user, signIn } = useAuth()

    const [error, setError] = useState(false)


    if (user) {

        return <CustomerHistoryPage kind={kind} />
    }


    return (

        <div>

            <button

                type="button"

                onClick={() => {

                    void signIn({

                        email: TEST_USER.email,

                        password: 'TestPassword123!'

                    }).catch(() => setError(true))
                }}
            >

                Start test session

            </button>


            {error && (

                <p role="alert">

                    Test authentication failed

                </p>
            )}

        </div>
    )
}


async function renderHistory(
    kind: HistoryKind
) {

    mockAuthentication()


    const queryClient = new QueryClient({

        defaultOptions: {

            queries: {

                retry: false
            },

            mutations: {

                retry: false
            }
        }
    })


    render(

        <QueryClientProvider client={queryClient}>

            <AuthProvider>

                <MemoryRouter>

                    <TestSession kind={kind} />

                </MemoryRouter>

            </AuthProvider>

        </QueryClientProvider>
    )


    const user = userEvent.setup()


    await user.click(

        screen.getByRole('button', {

            name: 'Start test session'
        })
    )


    return user
}


describe('Customer history integration', () => {


    it('displays customer orders', async () => {

        mockOrders()


        await renderHistory('orders')


        const table =
            await screen.findByRole('table')


        expect(

            within(table).getByText('Laptop')

        ).toBeInTheDocument()


        expect(

            within(table).getByText('Monitor')

        ).toBeInTheDocument()


        expect(

            within(table).getByText('Keyboard')

        ).toBeInTheDocument()
    })


    it('displays customer support tickets', async () => {

        mockTickets()


        await renderHistory('tickets')


        const table =
            await screen.findByRole('table')


        expect(

            within(table).getByText(
                'Damaged product received'
            )

        ).toBeInTheDocument()


        expect(

            within(table).getByText('#10')

        ).toBeInTheDocument()
    })


    it('performs server-side order searching', async () => {

        mockOrders()


        const user =
            await renderHistory('orders')


        await screen.findByRole('table')


        await user.type(

            screen.getByRole('searchbox'),

            'Laptop'
        )


        await waitFor(() => {

            const table = screen.getByRole('table')


            expect(

                within(table).getByText('Laptop')

            ).toBeInTheDocument()


            expect(

                within(table).queryByText('Monitor')

            ).not.toBeInTheDocument()
        })
    })


    it('filters orders by status', async () => {

        mockOrders()


        const user =
            await renderHistory('orders')


        await screen.findByRole('table')


        await user.selectOptions(

            screen.getByRole('combobox', {

                name: 'Status'
            }),

            'pending'
        )


        await waitFor(() => {

            const table = screen.getByRole('table')


            expect(

                within(table).getByText('Monitor')

            ).toBeInTheDocument()


            expect(

                within(table).queryByText('Laptop')

            ).not.toBeInTheDocument()
        })
    })


    it('loads the next page of orders', async () => {

        const orders = Array.from(

            { length: 21 },

            (_, index) => ({

                id: index + 1,

                customer_id: 12,

                product_name: `Product ${index + 1}`,

                status: 'pending'
            })
        )


        mockOrders(orders)


        const user =
            await renderHistory('orders')


        await screen.findByRole('table')


        await user.click(

            screen.getByRole('button', {

                name: 'Next'
            })
        )


        await waitFor(() => {

            const table = screen.getByRole('table')


            expect(

                within(table).getByText('Product 21')

            ).toBeInTheDocument()


            expect(

                within(table).queryByText('Product 1')

            ).not.toBeInTheDocument()
        })


        expect(

            screen.getByRole('button', {

                name: 'Next'
            })

        ).toBeDisabled()
    })


    it('displays an empty state for no matching records', async () => {

        mockOrders()


        const user =
            await renderHistory('orders')


        await screen.findByRole('table')


        await user.type(

            screen.getByRole('searchbox'),

            'Nonexistent product'
        )


        expect(

            await screen.findByRole('heading', {

                name: 'No matching records'
            })

        ).toBeInTheDocument()
    })


    it('recovers after a failed history request', async () => {

        server.use(

            http.get(

                '/api/profile/orders',

                () => HttpResponse.json(

                    {
                        detail: 'Internal server error'
                    },

                    { status: 500 }
                )
            )
        )


        const user =
            await renderHistory('orders')


        expect(

            await screen.findByRole('heading', {

                name: 'Unable to load records'
            })

        ).toBeInTheDocument()


        mockOrders()


        await user.click(

            screen.getByRole('button', {

                name: 'Try again'
            })
        )


        const table =
            await screen.findByRole('table')


        expect(

            within(table).getByText('Laptop')

        ).toBeInTheDocument()
    })
})
