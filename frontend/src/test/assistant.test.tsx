import {

    describe,

    expect,

    it,

    beforeAll,

    afterAll,

    vi

} from 'vitest'


import {

    render,

    screen,

    waitFor

} from '@testing-library/react'


import userEvent from '@testing-library/user-event'


import { useState } from 'react'


import { MemoryRouter } from 'react-router'


import {

    QueryClient,

    QueryClientProvider

} from '@tanstack/react-query'


import {

    http,

    HttpResponse

} from 'msw/http'


import { server } from './mocks/server'


import AuthProvider from '../features/auth/AuthProvider'

import { useAuth } from '../hooks/useAuth'

import AssistantPage from '../pages/AssistantPage'


const USER = {

    id: 7,

    email: 'customer@example.com',

    role: 'customer'
}


const CONVERSATION_ID =
    'd431c489-efc1-4d4d-bc62-19cd9873fb20'


const SECOND_CONVERSATION_ID =
    '9e8e6402-bf8e-4e4b-8f1e-9f6fbf5a8801'


const APPROVAL_ID =
    '86b981f8-7de9-4a1e-ab96-b055dd293e18'


const PENDING_APPROVAL = {

    approval_id: APPROVAL_ID,

    order_id: 5,

    complaint: 'Damaged laptop',

    status: 'pending',

    confirmation_required: true
}


const originalScrollDescriptor =
    Object.getOwnPropertyDescriptor(

        HTMLElement.prototype,

        'scrollIntoView'
    )


beforeAll(() => {

    Object.defineProperty(

        HTMLElement.prototype,

        'scrollIntoView',

        {
            configurable: true,

            value: vi.fn()
        }
    )
})


afterAll(() => {

    if (originalScrollDescriptor) {

        Object.defineProperty(

            HTMLElement.prototype,

            'scrollIntoView',

            originalScrollDescriptor
        )

    } else {

        Reflect.deleteProperty(

            HTMLElement.prototype,

            'scrollIntoView'
        )
    }
})


function mockAuthentication() {

    server.use(

        http.post(

            '/api/auth/login',

            () => HttpResponse.json({

                access_token: 'assistant-test-token',

                token_type: 'bearer'
            })
        ),


        http.get(

            '/api/auth/me',

            () => HttpResponse.json(USER)
        )
    )
}


function TestSession() {

    const { user, signIn } = useAuth()

    const [error, setError] = useState(false)


    if (user) {

        return <AssistantPage />
    }


    return (

        <div>

            <button

                type="button"

                onClick={() => {

                    void signIn({

                        email: USER.email,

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


async function renderAssistant() {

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

                    <TestSession />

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


    await screen.findByRole('heading', {

        name: 'AI Assistant',

        level: 1
    })


    return {

        user,

        queryClient
    }
}


async function sendMessage(

    user: ReturnType<typeof userEvent.setup>,

    message: string
) {

    await user.type(

        screen.getByRole('textbox', {

            name: 'Chat message'
        }),

        message
    )


    await user.click(

        screen.getByRole('button', {

            name: 'Send message'
        })
    )
}


function mockPendingApproval() {

    server.use(

        http.post(

            '/api/chat',

            () => HttpResponse.json({

                conversation_id: CONVERSATION_ID,

                customer_message: 'Create a support ticket',

                response: 'Please review your request.',

                pending_approval: PENDING_APPROVAL
            })
        )
    )
}


describe('AI assistant integration', () => {


    it('sends an authenticated chat request and displays its response', async () => {

        let submittedBody: unknown

        let authorization: string | null = null


        server.use(

            http.post(

                '/api/chat',

                async ({ request }) => {

                    submittedBody = await request.json()

                    authorization =
                        request.headers.get('Authorization')


                    return HttpResponse.json({

                        conversation_id: CONVERSATION_ID,

                        customer_message: 'Hello',

                        response: 'How can I help you?',

                        pending_approval: null
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(user, 'Hello')


        expect(

            await screen.findByText(
                'How can I help you?'
            )

        ).toBeInTheDocument()


        expect(submittedBody).toEqual({

            message: 'Hello',

            conversation_id: null
        })


        expect(authorization).toBe(

            'Bearer assistant-test-token'
        )
    })


    it('reuses the conversation ID for subsequent messages', async () => {

        const payloads: unknown[] = []


        server.use(

            http.post(

                '/api/chat',

                async ({ request }) => {

                    payloads.push(await request.json())


                    return HttpResponse.json({

                        conversation_id: CONVERSATION_ID,

                        customer_message: `Message ${payloads.length}`,

                        response: `Reply ${payloads.length}`,

                        pending_approval: null
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(user, 'First message')

        await screen.findByText('Reply 1')


        await sendMessage(user, 'Second message')

        await screen.findByText('Reply 2')


        expect(payloads).toEqual([

            {
                message: 'First message',

                conversation_id: null
            },

            {
                message: 'Second message',

                conversation_id: CONVERSATION_ID
            }
        ])
    })


    it('starts a new conversation with a null conversation ID', async () => {

        const payloads: unknown[] = []


        server.use(

            http.post(

                '/api/chat',

                async ({ request }) => {

                    payloads.push(await request.json())


                    return HttpResponse.json({

                        conversation_id:

                            payloads.length === 1

                                ? CONVERSATION_ID

                                : SECOND_CONVERSATION_ID,

                        customer_message: `Message ${payloads.length}`,

                        response: `Reply ${payloads.length}`,

                        pending_approval: null
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(user, 'First conversation')

        await screen.findByText('Reply 1')


        await user.click(

            screen.getByRole('button', {

                name: 'New conversation'
            })
        )


        expect(

            screen.queryByText('Reply 1')

        ).not.toBeInTheDocument()


        await sendMessage(user, 'New conversation message')

        await screen.findByText('Reply 2')


        expect(payloads[1]).toEqual({

            message: 'New conversation message',

            conversation_id: null
        })
    })


    it('preserves the message after an AI failure and allows recovery', async () => {

        server.use(

            http.post(

                '/api/chat',

                () => HttpResponse.json(

                    {
                        detail: 'AI service temporarily unavailable'
                    },

                    { status: 502 }
                )
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(user, 'Help with my order')


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'The AI assistant is temporarily unavailable'
        )


        expect(

            screen.getByRole('textbox', {

                name: 'Chat message'
            })

        ).toHaveValue('Help with my order')


        server.use(

            http.post(

                '/api/chat',

                () => HttpResponse.json({

                    conversation_id: CONVERSATION_ID,

                    customer_message: 'Help with my order',

                    response: 'Please provide your order ID.',

                    pending_approval: null
                })
            )
        )


        await user.click(

            screen.getByRole('button', {

                name: 'Send message'
            })
        )


        expect(

            await screen.findByText(
                'Please provide your order ID.'
            )

        ).toBeInTheDocument()


        expect(

            screen.queryByRole('alert')

        ).not.toBeInTheDocument()
    })


    it('prevents repeated sending while a request is pending', async () => {

        const chatRequest = vi.fn()


        let releaseRequest!: () => void


        const pendingResponse = new Promise<void>(resolve => {

            releaseRequest = resolve
        })


        server.use(

            http.post(

                '/api/chat',

                async () => {

                    chatRequest()


                    await pendingResponse


                    return HttpResponse.json({

                        conversation_id: CONVERSATION_ID,

                        customer_message: 'Hello',

                        response: 'Request completed.',

                        pending_approval: null
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        try {

            await sendMessage(user, 'Hello')


            await waitFor(() => {

                expect(chatRequest).toHaveBeenCalledTimes(1)
            })


            const sendButton = screen.getByRole('button', {

                name: 'Send message'
            })


            expect(sendButton).toBeDisabled()


            await user.click(sendButton)


            expect(chatRequest).toHaveBeenCalledTimes(1)

        } finally {

            releaseRequest()
        }


        await screen.findByText('Request completed.')


        expect(chatRequest).toHaveBeenCalledTimes(1)
    })
})


describe('Human approval integration', () => {


    it('approves a pending ticket and displays the confirmed ticket ID', async () => {

        mockPendingApproval()


        let submittedDecision: unknown


        server.use(

            http.post(

                '/api/approvals/confirm',

                async ({ request }) => {

                    submittedDecision = await request.json()


                    return HttpResponse.json({

                        status: 'completed',

                        ticket_id: 42,

                        ticket_created: true
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(
            user,
            'Create a support ticket'
        )


        const approveButton = await screen.findByRole(

            'button',

            {
                name: 'Approve ticket'
            }
        )


        await user.click(approveButton)


        expect(

            await screen.findByText('Ticket ID: #42')

        ).toBeInTheDocument()


        expect(submittedDecision).toEqual({

            conversation_id: CONVERSATION_ID,

            approval_id: APPROVAL_ID,

            approved: true
        })


        expect(

            screen.queryByRole('button', {

                name: 'Approve ticket'
            })

        ).not.toBeInTheDocument()
    })


    it('rejects a pending ticket', async () => {

        mockPendingApproval()


        let submittedDecision: unknown


        server.use(

            http.post(

                '/api/approvals/confirm',

                async ({ request }) => {

                    submittedDecision = await request.json()


                    return HttpResponse.json({

                        status: 'rejected',

                        ticket_created: false
                    })
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(
            user,
            'Create a support ticket'
        )


        await user.click(

            await screen.findByRole('button', {

                name: 'Reject'
            })
        )


        expect(

            await screen.findByText(
                /request rejected.*no ticket was created/i
            )

        ).toBeInTheDocument()


        expect(submittedDecision).toEqual({

            conversation_id: CONVERSATION_ID,

            approval_id: APPROVAL_ID,

            approved: false
        })
    })


    it('removes approval actions when the request expires', async () => {

        mockPendingApproval()

        server.use(

            http.post(

                '/api/approvals/confirm',

                () => HttpResponse.json(

                    {
                        detail: 'This approval has expired.'
                    },

                    { status: 410 }
                )
            )
        )

        const { user } = await renderAssistant()

        await sendMessage(
            user,
            'Create a support ticket'
        )

        await user.click(

            await screen.findByRole('button', {

                name: 'Approve ticket'
            })
        )

        expect(

            await screen.findByText('Approval expired')

        ).toBeInTheDocument()

        expect(

            screen.queryAllByRole('button', {

                name: /^(Approve ticket|Reject|Retry approval|Retry rejection)$/i
            })

        ).toHaveLength(0)

        expect(

            screen.queryByText(/Unable to confirm the outcome/i)

        ).not.toBeInTheDocument()
    })


    it('allows only the same decision to be retried after a failure', async () => {

        mockPendingApproval()


        const decisions: unknown[] = []


        server.use(

            http.post(

                '/api/approvals/confirm',

                async ({ request }) => {

                    decisions.push(await request.json())


                    return HttpResponse.json(

                        {
                            detail: 'Internal server error'
                        },

                        { status: 500 }
                    )
                }
            )
        )


        const { user } = await renderAssistant()


        await sendMessage(
            user,
            'Create a support ticket'
        )


        await user.click(

            await screen.findByRole('button', {

                name: 'Approve ticket'
            })
        )


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'Unable to confirm the outcome'
        )


        expect(

            screen.getByRole('button', {

                name: 'Reject'
            })

        ).toBeDisabled()


        server.use(

            http.post(

                '/api/approvals/confirm',

                async ({ request }) => {

                    decisions.push(await request.json())


                    return HttpResponse.json({

                        status: 'completed',

                        ticket_id: 42
                    })
                }
            )
        )


        await user.click(

            screen.getByRole('button', {

                name: 'Retry approval'
            })
        )


        expect(

            await screen.findByText('Ticket ID: #42')

        ).toBeInTheDocument()


        expect(decisions).toHaveLength(2)


        expect(decisions[0]).toEqual(decisions[1])
    })


    it('invalidates cached ticket history after approval', async () => {

        mockPendingApproval()


        server.use(

            http.post(

                '/api/approvals/confirm',

                () => HttpResponse.json({

                    status: 'completed',

                    ticket_id: 42,

                    ticket_created: true
                })
            )
        )


        const {

            user,

            queryClient

        } = await renderAssistant()


        const ticketQueryKey = [

            'customer-history',

            USER.id,

            'tickets',

            {
                limit: 20,

                offset: 0,

                q: '',

                status: ''
            }
        ]


        queryClient.setQueryData(

            ticketQueryKey,

            {
                items: [],

                limit: 20,

                offset: 0,

                has_more: false
            }
        )


        await sendMessage(
            user,
            'Create a support ticket'
        )


        await user.click(

            await screen.findByRole('button', {

                name: 'Approve ticket'
            })
        )


        await screen.findByText('Ticket ID: #42')


        await waitFor(() => {

            expect(

                queryClient.getQueryState(
                    ticketQueryKey
                )?.isInvalidated

            ).toBe(true)
        })
    })
})


describe('Persistent conversation integration', () => {

    const SECOND_CONVERSATION_ID =
        '8f71c39c-1ac4-47ab-95c7-2f737a791bc3'

    const SAVED_AT = '2026-12-22T12:00:00Z'


    function mockSavedConversations() {

        server.use(

            http.get('/api/conversations', () =>

                HttpResponse.json({

                    items: [

                        {
                            conversation_id: CONVERSATION_ID,
                            created_at: SAVED_AT,
                            last_message_at: SAVED_AT
                        },

                        {
                            conversation_id: SECOND_CONVERSATION_ID,
                            created_at: '2026-12-21T12:00:00Z',
                            last_message_at: '2026-12-21T12:00:00Z'
                        }
                    ],

                    limit: 20,

                    offset: 0,

                    has_more: false
                })
            ),

            http.get(
                '/api/conversations/:conversationId/messages',

                ({ params }) => {

                    const id = String(
                        params.conversationId
                    )

                    return HttpResponse.json({

                        conversation_id: id,

                        items: [

                            {
                                id: 1,

                                role: 'user',

                                content:
                                    id === CONVERSATION_ID
                                        ? 'Previously saved laptop question'
                                        : 'Previously saved monitor question',

                                created_at: SAVED_AT
                            },

                            {
                                id: 2,

                                role: 'assistant',

                                content:
                                    'Your previous assistant response',

                                created_at: SAVED_AT
                            }
                        ],

                        has_more: false,

                        next_before_id: null
                    })
                }
            ),

            http.get(
                '/api/conversations/:conversationId/approvals',

                () => HttpResponse.json({

                    items: [],

                    limit: 20,

                    offset: 0,

                    has_more: false
                })
            )
        )
    }


    it('restores the most recent conversation and continues its ID', async () => {

        mockSavedConversations()

        const payloads: unknown[] = []

        server.use(

            http.post('/api/chat', async ({ request }) => {

                const body = await request.json() as {

                    message: string

                    conversation_id: string | null
                }

                payloads.push(body)

                return HttpResponse.json({

                    conversation_id: CONVERSATION_ID,

                    customer_message: body.message,

                    response: 'Restored conversation continued',

                    pending_approval: null
                })
            })
        )

        const { user } = await renderAssistant()

        expect(

            await screen.findByText(
                'Previously saved laptop question'
            )

        ).toBeInTheDocument()

        expect(

            screen.getByText(
                'Your previous assistant response'
            )

        ).toBeInTheDocument()

        await sendMessage(
            user,
            'Continue our previous discussion'
        )

        await screen.findByText(
            'Restored conversation continued'
        )

        expect(payloads).toEqual([{

            message: 'Continue our previous discussion',

            conversation_id: CONVERSATION_ID
        }])
    })


    it('switches between saved conversations', async () => {

        mockSavedConversations()

        const { user } = await renderAssistant()

        await screen.findByText(
            'Previously saved laptop question'
        )

        await user.click(

            screen.getByRole('button', {

                name: /Conversation 8f71c39c/
            })
        )

        expect(

            await screen.findByText(
                'Previously saved monitor question'
            )

        ).toBeInTheDocument()

        expect(

            screen.queryByText(
                'Previously saved laptop question'
            )

        ).not.toBeInTheDocument()
    })


    it('starts a fresh conversation after restoring saved history', async () => {

        mockSavedConversations()

        const payloads: unknown[] = []

        server.use(

            http.post('/api/chat', async ({ request }) => {

                const body = await request.json() as {

                    message: string
                    conversation_id: string | null
                }

                payloads.push(body)

                return HttpResponse.json({

                    conversation_id: SECOND_CONVERSATION_ID,

                    customer_message: body.message,

                    response: 'Fresh conversation response',

                    pending_approval: null
                })
            })
        )

        const { user } = await renderAssistant()

        await screen.findByText(
            'Previously saved laptop question'
        )

        await user.click(

            screen.getByRole('button', {
                name: 'New conversation'
            })
        )

        expect(

            screen.queryByText(
                'Previously saved laptop question'
            )

        ).not.toBeInTheDocument()

        await sendMessage(
            user,
            'This is a new request'
        )

        await screen.findByText(
            'Fresh conversation response'
        )

        expect(payloads).toEqual([{

            message: 'This is a new request',

            conversation_id: null
        }])
    })


    it('restores saved approval states without reopening resolved requests', async () => {

        mockSavedConversations()

        const base = {

            order_id: 5,

            created_at: SAVED_AT,

            expires_at: '2099-12-22T12:30:00Z'
        }

        server.use(

            http.get(
                '/api/conversations/:conversationId/approvals',

                () => HttpResponse.json({

                    items: [

                        {
                            ...base,

                            approval_id: APPROVAL_ID,

                            complaint: 'Saved pending complaint',

                            status: 'pending',

                            ticket_id: null
                        },

                        {
                            ...base,

                            approval_id:
                                '18b936c4-c312-4135-8224-458d719a0002',

                            complaint: 'Saved completed complaint',

                            status: 'completed',

                            ticket_id: 42
                        },

                        {
                            ...base,

                            approval_id:
                                '18b936c4-c312-4135-8224-458d719a0003',

                            complaint: 'Saved expired complaint',

                            status: 'expired',

                            ticket_id: null
                        },

                        {
                            ...base,

                            approval_id:
                                '18b936c4-c312-4135-8224-458d719a0004',

                            complaint: 'Saved rejected complaint',

                            status: 'rejected',

                            ticket_id: null
                        }
                    ],

                    limit: 20,

                    offset: 0,

                    has_more: false
                })
            )
        )

        await renderAssistant()

        expect(

            await screen.findByText(
                'Saved completed complaint'
            )

        ).toBeInTheDocument()

        expect(

            screen.getByText('Ticket ID: #42')

        ).toBeInTheDocument()

        expect(

            screen.getByText(
                'Saved expired complaint'
            )

        ).toBeInTheDocument()

        expect(

            screen.getByText(
                'Saved rejected complaint'
            )

        ).toBeInTheDocument()

        expect(

            screen.getAllByRole('button', {
                name: 'Approve ticket'
            })

        ).toHaveLength(1)

        expect(

            screen.getAllByRole('button', {
                name: 'Reject'
            })

        ).toHaveLength(1)
    })


    it('recovers when initial conversation restoration fails', async () => {

        server.use(

            http.get('/api/conversations', () =>

                HttpResponse.json(

                    {
                        detail: 'Service unavailable'
                    },

                    { status: 503 }
                )
            )
        )

        const { user } = await renderAssistant()

        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'Unable to restore your conversations'
        )

        expect(

            screen.getByRole('textbox', {
                name: 'Chat message'
            })

        ).toBeDisabled()

        mockSavedConversations()

        await user.click(

            screen.getByRole('button', {
                name: 'Reload conversation history'
            })
        )

        expect(

            await screen.findByText(
                'Previously saved laptop question'
            )

        ).toBeInTheDocument()

        expect(

            screen.queryByRole('alert')

        ).not.toBeInTheDocument()
    })
})
