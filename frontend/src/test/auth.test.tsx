import {
    describe,
    expect,
    it
} from 'vitest'

import {
    render,
    screen
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'

import {
    MemoryRouter,
    Routes,
    Route
} from 'react-router'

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

import LoginPage from '../pages/LoginPage'

import ProtectedRoute from '../routes/ProtectedRoute'

import { useAuth } from '../hooks/useAuth'


const TEST_USER = {

    id: 7,

    email: 'customer@example.com',

    role: 'customer'
}


const TEST_TOKEN = 'fake-test-access-token'


function mockSuccessfulLogin() {

    server.use(

        http.post(
            '/api/auth/login',
            () => {

                return HttpResponse.json({

                    access_token: TEST_TOKEN,

                    token_type: 'bearer'
                })
            }
        ),

        http.get(
            '/api/auth/me',
            ({ request }) => {

                if (
                    request.headers.get('Authorization')
                    !== `Bearer ${TEST_TOKEN}`
                ) {

                    return HttpResponse.json(

                        {
                            detail: 'Invalid access token'
                        },

                        { status: 401 }
                    )
                }

                return HttpResponse.json(TEST_USER)
            }
        )
    )
}


function WorkspaceProbe() {

    const {

        user,

        signOut,

        request

    } = useAuth()


    async function checkSession() {

        try {

            await request('/profile/me')

        } catch {

            // The authentication provider handles
            // an expired session.
        }
    }


    return (
        <div>

            <h1>Protected workspace</h1>

            <p>{user?.email}</p>


            <button

                type="button"

                onClick={signOut}

            >

                Logout

            </button>


            <button

                type="button"

                onClick={() => void checkSession()}

            >

                Check session

            </button>

        </div>
    )
}


function renderAuthentication(
    initialPath = '/login'
) {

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


    return render(

        <QueryClientProvider client={queryClient}>

            <AuthProvider>

                <MemoryRouter
                    initialEntries={[initialPath]}
                >

                    <Routes>

                        <Route

                            path="/login"

                            element={<LoginPage />}

                        />


                        <Route element={<ProtectedRoute />}>

                            <Route

                                path="/"

                                element={<WorkspaceProbe />}

                            />

                        </Route>

                    </Routes>

                </MemoryRouter>

            </AuthProvider>

        </QueryClientProvider>
    )
}


async function submitLogin() {

    const user = userEvent.setup()


    await user.type(

        screen.getByLabelText('Email address'),

        TEST_USER.email
    )


    await user.type(

        screen.getByLabelText('Password', {
            exact: true
        }),

        'TestPassword123!'
    )


    await user.click(

        screen.getByRole('button', {

            name: 'Sign in'
        })
    )


    return user
}


describe('Authentication integration', () => {


    it('redirects unauthenticated users to login', async () => {

        renderAuthentication('/')


        expect(

            await screen.findByRole('heading', {
                name: 'Welcome to SupportAI'
            })

        ).toBeInTheDocument()


        expect(

            screen.queryByText('Protected workspace')

        ).not.toBeInTheDocument()
    })


    it('logs in and retrieves the authenticated user', async () => {

        mockSuccessfulLogin()

        renderAuthentication()


        await submitLogin()


        expect(

            await screen.findByRole('heading', {
                name: 'Protected workspace'
            })

        ).toBeInTheDocument()


        expect(

            screen.getByText(TEST_USER.email)

        ).toBeInTheDocument()
    })


    it('rejects invalid login credentials', async () => {

        server.use(

            http.post(

                '/api/auth/login',

                () => HttpResponse.json(

                    {
                        detail: 'Invalid email or password'
                    },

                    { status: 401 }
                )
            )
        )


        renderAuthentication()

        await submitLogin()


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(/invalid|incorrect/i)


        expect(

            screen.queryByText('Protected workspace')

        ).not.toBeInTheDocument()
    })


    it('rejects non-customer accounts', async () => {

        mockSuccessfulLogin()


        server.use(

            http.get(

                '/api/auth/me',

                () => HttpResponse.json({

                    ...TEST_USER,

                    role: 'admin'
                })
            )
        )


        renderAuthentication()

        await submitLogin()


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'A customer account is required.'
        )


        expect(

            screen.queryByText('Protected workspace')

        ).not.toBeInTheDocument()
    })


    it('handles an unavailable authentication service', async () => {

        server.use(

            http.post(

                '/api/auth/login',

                () => HttpResponse.json(

                    {
                        detail: 'Internal server error'
                    },

                    { status: 500 }
                )
            )
        )


        renderAuthentication()

        await submitLogin()


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'Unable to sign in. Please try again.'
        )
    })


    it('rejects a malformed token response', async () => {

        server.use(

            http.post(

                '/api/auth/login',

                () => HttpResponse.json({

                    token_type: 'bearer'
                })
            )
        )


        renderAuthentication()

        await submitLogin()


        expect(

            await screen.findByRole('alert')

        ).toBeInTheDocument()


        expect(

            screen.queryByText('Protected workspace')

        ).not.toBeInTheDocument()
    })


    it('logs out and returns to the login page', async () => {

        mockSuccessfulLogin()

        renderAuthentication()


        const user = await submitLogin()


        await screen.findByRole('heading', {
            name: 'Protected workspace'
        })


        await user.click(

            screen.getByRole('button', {
                name: 'Logout'
            })
        )


        expect(

            await screen.findByRole('heading', {
                name: 'Welcome to SupportAI'
            })

        ).toBeInTheDocument()


        expect(

            screen.queryByText('Protected workspace')

        ).not.toBeInTheDocument()
    })


    it('logs out when an authenticated request returns 401', async () => {

        mockSuccessfulLogin()


        server.use(

            http.get(

                '/api/profile/me',

                () => HttpResponse.json(

                    {
                        detail: 'Invalid or expired access token'
                    },

                    { status: 401 }
                )
            )
        )


        renderAuthentication()


        const user = await submitLogin()


        await screen.findByRole('heading', {
            name: 'Protected workspace'
        })


        await user.click(

            screen.getByRole('button', {
                name: 'Check session'
            })
        )


        expect(

            await screen.findByRole('heading', {
                name: 'Welcome to SupportAI'
            })

        ).toBeInTheDocument()
    })
})
