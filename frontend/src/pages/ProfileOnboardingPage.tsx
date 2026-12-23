import {
    useMutation,
    useQueryClient
} from '@tanstack/react-query'

import { useForm } from 'react-hook-form'

import { zodResolver } from '@hookform/resolvers/zod'

import { UserRound } from 'lucide-react'

import { useAuth } from '../hooks/useAuth'
import { ApiError } from '../api/client'

import {
    ProfileFormSchema,
    CustomerProfileSchema
} from '../types/registration'

import type { ProfileValues } from '../types/registration'


export default function ProfileOnboardingPage() {

    const { user, request, signOut } = useAuth()

    const queryClient = useQueryClient()

    const {
        register,
        handleSubmit,
        formState: { errors }
    } = useForm<ProfileValues>({

        resolver: zodResolver(ProfileFormSchema),

        defaultValues: {
            name: ''
        }
    })


    const profileMutation = useMutation({

        mutationFn: async (values: ProfileValues) => {

            const data = await request('/profile/create', {

                method: 'POST',

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify(values)
            })

            return CustomerProfileSchema.parse(data)
        },

        onSuccess: async () => {

            await queryClient.invalidateQueries({
                queryKey: ['customer-profile', user?.id]
            })
        }
    })


    async function onSubmit(values: ProfileValues) {

        try {

            await profileMutation.mutateAsync(values)

        } catch {
            // The mutation state supplies the displayed error.
        }
    }


    const errorMessage =
        profileMutation.error instanceof ApiError &&
        profileMutation.error.status === 409

            ? 'Unable to create profile. Check whether it already exists.'

            : 'Profile creation failed. Please try again.'


    return (
        <div className="
            flex min-h-screen items-center
            justify-center bg-slate-100 p-6
        ">

            <section className="
                w-full max-w-md rounded-2xl
                border border-slate-200 bg-white
                p-8 shadow-sm
            ">

                <UserRound
                    size={36}
                    className="mx-auto mb-4 text-blue-600"
                />

                <h1 className="text-center text-2xl font-bold">
                    Complete your profile
                </h1>

                <p className="mt-2 text-center text-sm text-slate-500">
                    Enter your name to access your customer workspace.
                </p>

                <form
                    noValidate
                    onSubmit={handleSubmit(onSubmit)}
                    className="mt-8 space-y-5"
                >

                    <div>
                        <label
                            htmlFor="name"
                            className="mb-2 block text-sm font-medium"
                        >
                            Full name
                        </label>

                        <input
                            id="name"
                            autoComplete="name"
                            {...register('name')}
                            disabled={profileMutation.isPending}
                            aria-invalid={!!errors.name}
                            aria-describedby="name-error"
                            className="
                                w-full rounded-lg border
                                border-slate-300 px-4 py-3
                            "
                        />

                        {errors.name && (
                            <p
                                id="name-error"
                                role="alert"
                                className="mt-1 text-sm text-red-600"
                            >
                                {errors.name.message}
                            </p>
                        )}
                    </div>

                    {profileMutation.isError && (
                        <p
                            role="alert"
                            className="rounded-lg bg-red-50 p-3 text-red-700"
                        >
                            {errorMessage}
                        </p>
                    )}

                    <button
                        type="submit"
                        disabled={profileMutation.isPending}
                        className="
                            w-full rounded-lg bg-blue-600
                            px-4 py-3 font-medium text-white
                            disabled:opacity-50
                        "
                    >
                        {profileMutation.isPending
                            ? 'Creating profile...'
                            : 'Complete profile'}
                    </button>

                </form>

                <div className="mt-5 flex justify-between text-sm">

                    <button
                        type="button"
                        disabled={profileMutation.isPending}
                        onClick={() => void queryClient.invalidateQueries({
                            queryKey: ['customer-profile', user?.id]
                        })}
                        className="text-blue-600"
                    >
                        Check profile again
                    </button>

                    <button
                        type="button"
                        onClick={signOut}
                        className="text-slate-600"
                    >
                        Log out
                    </button>

                </div>

            </section>

        </div>
    )
}
