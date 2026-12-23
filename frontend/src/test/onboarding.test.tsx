import {

    describe,

    expect,

    it,

    vi

} from 'vitest'


import {

    render,

    screen,

    waitFor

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

import RegisterPage from '../pages/RegisterPage'

import LoginPage from '../pages/LoginPage'

import ProtectedRoute from '../routes/ProtectedRoute'

import CustomerProfileGate from '../routes/CustomerProfileGate'


const TEST_USER = {

    id: 7,

    email: 'customer@example.com',

    role: 'customer'
}


const TEST_PROFILE = {

    customer_id: 12,

    name: 'Test Customer',

    email: TEST_USER.email
}


function renderApplication(
    initialPath = '/register'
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

                            path="/register"

                            element={<RegisterPage />}

                        />


                        <Route

                            path="/login"

                            element={<LoginPage />}

                        />


                        <Route element={<ProtectedRoute />}>

                            <Route element={<CustomerProfileGate />}>

                                <Route

                                    path="/"

                                    element={
                                        <h1>Customer workspace ready</h1>
                                    }

                                />

                            </Route>

                        </Route>

                    </Routes>

                </MemoryRouter>

            </AuthProvider>

        </QueryClientProvider>
    )
}


function getInput(
    container: HTMLElement,
    name: string
) {

    const input =
        container.querySelector<HTMLInputElement>(
            `input[name="${name}"]`
        )

    if (!input) {

        throw new Error(
            `Input not found: ${name}`
        )
    }

    return input
}


function getSubmitButton(
    container: HTMLElement
) {

    const button =
        container.querySelector<HTMLButtonElement>(
            'button[type="submit"]'
        )

    if (!button) {

        throw new Error(
            'Submit button not found'
        )
    }

    return button
}


async function submitRegistration(

    container: HTMLElement,

    confirmPassword = 'TestPassword123!'

) {

    const user = userEvent.setup()


    await user.type(

        getInput(container, 'email'),

        TEST_USER.email
    )


    await user.type(

        getInput(container, 'password'),

        'TestPassword123!'
    )


    await user.type(

        getInput(container, 'confirmPassword'),

        confirmPassword
    )


    await user.click(
        getSubmitButton(container)
    )


    return user
}


function mockLogin() {

    server.use(

        http.post(

            '/api/auth/login',

            () => HttpResponse.json({

                access_token: 'fake-onboarding-token',

                token_type: 'bearer'
            })
        ),


        http.get(

            '/api/auth/me',

            () => HttpResponse.json(TEST_USER)
        )
    )
}


async function login() {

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


describe('Customer registration', () => {


    it('registers an account successfully', async () => {

        let submittedBody: unknown


        server.use(

            http.post(

                '/api/auth/register',

                async ({ request }) => {

                    submittedBody = await request.json()

                    return HttpResponse.json(

                        TEST_USER,

                        { status: 201 }
                    )
                }
            )
        )


        const { container } = renderApplication()


        await submitRegistration(container)


        expect(

            await screen.findByText(/account created/i)

        ).toBeInTheDocument()


        expect(submittedBody).toEqual({

            email: TEST_USER.email,

            password: 'TestPassword123!'
        })
    })


    it('blocks mismatched passwords', async () => {

        const register = vi.fn()


        server.use(

            http.post(

                '/api/auth/register',

                () => {

                    register()

                    return HttpResponse.json(

                        TEST_USER,

                        { status: 201 }
                    )
                }
            )
        )


        const { container } = renderApplication()


        await submitRegistration(

            container,

            'DifferentPassword123!'
        )


        expect(

            await screen.findByText(/match/i)

        ).toBeInTheDocument()


        expect(register).not.toHaveBeenCalled()
    })


    it('handles a duplicate email address', async () => {

        server.use(

            http.post(

                '/api/auth/register',

                () => HttpResponse.json(

                    {
                        detail: 'Email already registered'
                    },

                    { status: 409 }
                )
            )
        )


        const { container } = renderApplication()


        await submitRegistration(container)


        expect(

            await screen.findByRole('alert')

        ).toHaveTextContent(
            'This email is already registered'
        )
    })
})


describe('Customer profile onboarding', () => {


    it('shows onboarding when a customer profile is missing', async () => {

        mockLogin()


        server.use(

            http.get(

                '/api/profile/me',

                () => HttpResponse.json(

                    {
                        detail: 'Customer profile required'
                    },

                    { status: 403 }
                )
            )
        )


        const { container } =
            renderApplication('/login')


        await login()


        await waitFor(() => {

            expect(

                getInput(container, 'name')

            ).toBeInTheDocument()
        })


        expect(

            screen.queryByText('Customer workspace ready')

        ).not.toBeInTheDocument()
    })


    it('allows customers with existing profiles to enter the workspace', async () => {

        mockLogin()


        server.use(

            http.get(

                '/api/profile/me',

                () => HttpResponse.json(TEST_PROFILE)
            )
        )


        renderApplication('/login')


        await login()


        expect(

            await screen.findByRole('heading', {

                name: 'Customer workspace ready'
            })

        ).toBeInTheDocument()
    })


    it('creates a profile and unlocks the workspace', async () => {

        mockLogin()


        let profileCreated = false

        let submittedBody: unknown


        server.use(

            http.get(

                '/api/profile/me',

                () => {

                    if (!profileCreated) {

                        return HttpResponse.json(

                            {
                                detail: 'Customer profile required'
                            },

                            { status: 403 }
                        )
                    }


                    return HttpResponse.json(
                        TEST_PROFILE
                    )
                }
            ),


            http.post(

                '/api/profile/create',

                async ({ request }) => {

                    submittedBody =
                        await request.json()

                    profileCreated = true


                    return HttpResponse.json(

                        {
                            user_id: TEST_USER.id,

                            ...TEST_PROFILE
                        },

                        { status: 201 }
                    )
                }
            )
        )


        const { container } =
            renderApplication('/login')


        const user = await login()


        const nameInput = await waitFor(() =>

            getInput(container, 'name')
        )


        await user.type(

            nameInput,

            'Test Customer'
        )


        await user.click(
            getSubmitButton(container)
        )


        expect(

            await screen.findByRole('heading', {

                name: 'Customer workspace ready'
            })

        ).toBeInTheDocument()


        expect(submittedBody).toEqual({

            name: 'Test Customer'
        })


        expect(profileCreated).toBe(true)
    })


    it('does not treat a profile service failure as a missing profile', async () => {

        mockLogin()


        server.use(

            http.get(

                '/api/profile/me',

                () => HttpResponse.json(

                    {
                        detail: 'Internal server error'
                    },

                    { status: 500 }
                )
            )
        )


        const { container } =
            renderApplication('/login')


        await login()


        expect(

            await screen.findByRole('heading', {

                name: 'Unable to verify your profile'
            })

        ).toBeInTheDocument()


        expect(

            container.querySelector('input[name="name"]')

        ).not.toBeInTheDocument()


        expect(

            screen.queryByText('Customer workspace ready')

        ).not.toBeInTheDocument()
    })
})
