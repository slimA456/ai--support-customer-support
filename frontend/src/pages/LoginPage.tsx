import { useState } from 'react'

import type { FormEvent } from 'react'

import { Navigate, Link } from 'react-router'

import {
    Headset,
    Eye,
    EyeOff
} from 'lucide-react'

import { useAuth } from '../hooks/useAuth'

import { ApiError } from '../api/client'


export default function LoginPage() {

    const { user, signIn } = useAuth()

    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')

    const [showPassword, setShowPassword] =
        useState(false)

    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')


    async function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault()

        if (loading) return

        setError('')
        setLoading(true)

        try {

            await signIn({
                email: email.trim(),
                password
            })

        } catch (error) {

            if (
                error instanceof ApiError &&
                error.status === 401
            ) {

                setError('Invalid email or password.')

            } else if (
                error instanceof ApiError &&
                error.status === 403
            ) {

                setError('A customer account is required.')

            } else {

                setError(
                    'Unable to sign in. Please try again.'
                )
            }

        } finally {

            setPassword('')
            setLoading(false)
        }
    }


    if (user) {

        return <Navigate to="/" replace />
    }


    return (
        <div className="
            flex min-h-screen items-center
            justify-center bg-slate-100 p-6
        ">

            <div className="
                w-full max-w-md rounded-2xl
                border border-slate-200
                bg-white p-8 shadow-sm
            ">

                <div className="mb-8 text-center">

                    <div className="
                        mx-auto mb-4 flex h-14 w-14
                        items-center justify-center
                        rounded-xl bg-blue-600 text-white
                    ">
                        <Headset size={28} />
                    </div>

                    <h1 className="text-2xl font-bold">
                        Welcome to SupportAI
                    </h1>

                    <p className="mt-2 text-sm text-slate-500">
                        Sign in to your customer workspace.
                    </p>

                </div>

                <form
                    onSubmit={handleSubmit}
                    className="space-y-5"
                >

                    <div>
                        <label
                            htmlFor="email"
                            className="mb-2 block text-sm font-medium"
                        >
                            Email address
                        </label>

                        <input
                            id="email"
                            type="email"
                            autoComplete="username"
                            value={email}
                            maxLength={150}
                            required
                            disabled={loading}
                            onChange={event =>
                                setEmail(event.target.value)
                            }
                            className="
                                w-full rounded-lg border
                                border-slate-300 px-4 py-3
                            "
                            placeholder="you@example.com"
                        />
                    </div>

                    <div>
                        <label
                            htmlFor="password"
                            className="mb-2 block text-sm font-medium"
                        >
                            Password
                        </label>

                        <div className="relative">

                            <input
                                id="password"
                                type={showPassword ? 'text' : 'password'}
                                autoComplete="current-password"
                                value={password}
                                maxLength={128}
                                required
                                disabled={loading}
                                onChange={event =>
                                    setPassword(event.target.value)
                                }
                                className="
                                    w-full rounded-lg border
                                    border-slate-300 px-4 py-3 pr-12
                                "
                            />

                            <button
                                type="button"
                                aria-label={
                                    showPassword
                                        ? 'Hide password'
                                        : 'Show password'
                                }
                                onClick={() =>
                                    setShowPassword(previous => !previous)
                                }
                                className="
                                    absolute right-4 top-1/2
                                    -translate-y-1/2 text-slate-500
                                "
                            >
                                {showPassword
                                    ? <EyeOff size={19} />
                                    : <Eye size={19} />
                                }
                            </button>

                        </div>
                    </div>

                    {error && (
                        <p
                            role="alert"
                            className="
                                rounded-lg bg-red-50 p-3
                                text-sm text-red-700
                            "
                        >
                            {error}
                        </p>
                    )}

                    <button
                        type="submit"
                        disabled={loading}
                        className="
                            w-full rounded-lg bg-blue-600
                            px-4 py-3 font-medium text-white
                            hover:bg-blue-700 disabled:opacity-50
                        "
                    >
                        {loading ? 'Signing in...' : 'Sign in'}
                    </button>

                </form>

                <p className="mt-6 text-center text-sm">
                    Don't have an account?{' '}
                    <Link
                        to="/register"
                        className="font-medium text-blue-600"
                    >
                        Create account
                    </Link>
                </p>

            </div>

        </div>
    )
}
