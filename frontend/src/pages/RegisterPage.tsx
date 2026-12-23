import { useState } from 'react'

import { Link, Navigate } from 'react-router'

import { useForm } from 'react-hook-form'

import { zodResolver } from '@hookform/resolvers/zod'

import { Headset, CheckCircle } from 'lucide-react'

import { useAuth } from '../hooks/useAuth'
import { registerUser } from '../api/registration'
import { ApiError } from '../api/client'

import {
    RegistrationSchema
} from '../types/registration'

import type {
    RegistrationValues
} from '../types/registration'


export default function RegisterPage() {

    const { user } = useAuth()

    const [created, setCreated] = useState(false)

    const {
        register,
        handleSubmit,
        reset,
        setError,
        formState: {
            errors,
            isSubmitting
        }
    } = useForm<RegistrationValues>({

        resolver: zodResolver(RegistrationSchema),

        defaultValues: {
            email: '',
            password: '',
            confirmPassword: ''
        }
    })


    async function onSubmit(
        values: RegistrationValues
    ) {

        try {

            await registerUser({
                email: values.email,
                password: values.password
            })

            reset()

            setCreated(true)

        } catch (error) {

            if (
                error instanceof ApiError &&
                error.status === 409
            ) {

                setError('email', {
                    message: 'This email is already registered'
                })

            } else {

                setError('root', {
                    message: 'Unable to create your account. Please try again.'
                })
            }
        }
    }


    if (user) {
        return <Navigate to="/" replace />
    }


    const inputClass = `
        w-full rounded-lg border border-slate-300
        px-4 py-3
    `


    return (
        <div className="
            flex min-h-screen items-center
            justify-center bg-slate-100 p-6
        ">

            <div className="
                w-full max-w-md rounded-2xl
                border border-slate-200 bg-white
                p-8 shadow-sm
            ">

                {created ? (

                    <div className="space-y-5 text-center">

                        <CheckCircle
                            size={48}
                            className="mx-auto text-emerald-600"
                        />

                        <h1 className="text-2xl font-bold">
                            Account created
                        </h1>

                        <p className="text-sm text-slate-500">
                            Sign in to complete your customer profile.
                        </p>

                        <Link
                            to="/login"
                            className="
                                block rounded-lg bg-blue-600
                                px-4 py-3 font-medium text-white
                            "
                        >
                            Continue to sign in
                        </Link>

                    </div>

                ) : (

                    <>

                        <div className="mb-8 text-center">

                            <div className="
                                mx-auto mb-4 flex h-14 w-14
                                items-center justify-center
                                rounded-xl bg-blue-600 text-white
                            ">
                                <Headset size={28} />
                            </div>

                            <h1 className="text-2xl font-bold">
                                Create your account
                            </h1>

                        </div>

                        <form
                            noValidate
                            onSubmit={handleSubmit(onSubmit)}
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
                                    {...register('email')}
                                    disabled={isSubmitting}
                                    aria-invalid={!!errors.email}
                                    aria-describedby="email-error"
                                    className={inputClass}
                                />

                                {errors.email && (
                                    <p
                                        id="email-error"
                                        role="alert"
                                        className="mt-1 text-sm text-red-600"
                                    >
                                        {errors.email.message}
                                    </p>
                                )}
                            </div>

                            <div>
                                <label
                                    htmlFor="password"
                                    className="mb-2 block text-sm font-medium"
                                >
                                    Password
                                </label>

                                <input
                                    id="password"
                                    type="password"
                                    autoComplete="new-password"
                                    {...register('password')}
                                    disabled={isSubmitting}
                                    aria-invalid={!!errors.password}
                                    aria-describedby="password-help"
                                    className={inputClass}
                                />

                                <p
                                    id="password-help"
                                    className="mt-1 text-sm text-slate-500"
                                >
                                    {errors.password?.message ??
                                        'Use at least 12 characters.'}
                                </p>
                            </div>

                            <div>
                                <label
                                    htmlFor="confirmPassword"
                                    className="mb-2 block text-sm font-medium"
                                >
                                    Confirm password
                                </label>

                                <input
                                    id="confirmPassword"
                                    type="password"
                                    autoComplete="new-password"
                                    {...register('confirmPassword')}
                                    disabled={isSubmitting}
                                    aria-invalid={!!errors.confirmPassword}
                                    aria-describedby="confirmation-error"
                                    className={inputClass}
                                />

                                {errors.confirmPassword && (
                                    <p
                                        id="confirmation-error"
                                        role="alert"
                                        className="mt-1 text-sm text-red-600"
                                    >
                                        {errors.confirmPassword.message}
                                    </p>
                                )}
                            </div>

                            {errors.root && (
                                <p
                                    role="alert"
                                    className="
                                        rounded-lg bg-red-50
                                        p-3 text-sm text-red-700
                                    "
                                >
                                    {errors.root.message}
                                </p>
                            )}

                            <button
                                type="submit"
                                disabled={isSubmitting}
                                className="
                                    w-full rounded-lg bg-blue-600
                                    px-4 py-3 font-medium text-white
                                    hover:bg-blue-700
                                    disabled:opacity-50
                                "
                            >
                                {isSubmitting
                                    ? 'Creating account...'
                                    : 'Create account'}
                            </button>

                        </form>

                        <p className="mt-6 text-center text-sm">
                            Already registered?{' '}
                            <Link
                                to="/login"
                                className="font-medium text-blue-600"
                            >
                                Sign in
                            </Link>
                        </p>

                    </>

                )}

            </div>

        </div>
    )
}
