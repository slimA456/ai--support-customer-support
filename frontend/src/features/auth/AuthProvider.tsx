import {
    useState,
    useRef,
    useEffect
} from 'react'

import type { PropsWithChildren } from 'react'

import { useQueryClient } from '@tanstack/react-query'

import { AuthContext } from './AuthContext'

import {
    loginUser,
    getCurrentUser,
    authenticatedRequest
} from '../../api/auth'

import { ApiError } from '../../api/client'

import type {
    User,
    LoginCredentials
} from '../../types/auth'


interface AuthSession {

    token: string
    user: User
}


export default function AuthProvider({
    children
}: PropsWithChildren) {

    const [user, setUser] =
        useState<User | null>(null)

    const sessionRef =
        useRef<AuthSession | null>(null)

    const loginOperation =
        useRef<AbortController | null>(null)

    const queryClient = useQueryClient()


    useEffect(() => {

        return () => {

            loginOperation.current?.abort()
        }

    }, [])


    async function signIn(
        credentials: LoginCredentials
    ): Promise<void> {

        loginOperation.current?.abort()

        const controller = new AbortController()

        loginOperation.current = controller

        try {

            const tokenResponse = await loginUser(
                credentials,
                controller.signal
            )

            const authenticatedUser = await getCurrentUser(
                tokenResponse.access_token,
                controller.signal
            )

            if (controller.signal.aborted) {

                throw new DOMException(
                    'Login cancelled',
                    'AbortError'
                )
            }

            if (authenticatedUser.role !== 'customer') {

                throw new ApiError(
                    403,
                    'Customer account required'
                )
            }

            queryClient.clear()

            sessionRef.current = {
                token: tokenResponse.access_token,
                user: authenticatedUser
            }

            setUser(authenticatedUser)

        } finally {

            if (loginOperation.current === controller) {

                loginOperation.current = null
            }
        }
    }


    function signOut(): void {

        loginOperation.current?.abort()

        sessionRef.current = null

        setUser(null)

        queryClient.clear()
    }


    async function request(
        path: `/${string}`,
        options: RequestInit = {}
    ): Promise<unknown> {

        const activeSession = sessionRef.current

        if (!activeSession) {

            throw new ApiError(
                401,
                'Authentication required'
            )
        }

        try {

            const result = await authenticatedRequest(
                path,
                activeSession.token,
                options
            )

            if (sessionRef.current !== activeSession) {

                throw new DOMException(
                    'Session changed',
                    'AbortError'
                )
            }

            return result

        } catch (error) {

            if (
                error instanceof ApiError &&
                error.status === 401 &&
                sessionRef.current === activeSession
            ) {

                signOut()
            }

            throw error
        }
    }


    return (
        <AuthContext.Provider
            value={{
                user,
                signIn,
                signOut,
                request
            }}
        >
            {children}
        </AuthContext.Provider>
    )
}
