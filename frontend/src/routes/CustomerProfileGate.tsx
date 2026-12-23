import { Navigate, Outlet } from 'react-router'

import { useAuth } from '../hooks/useAuth'

import {
    useCustomerProfile
} from '../hooks/useCustomerProfile'

import ProfileOnboardingPage from '../pages/ProfileOnboardingPage'


export default function CustomerProfileGate() {

    const { user, signOut } = useAuth()

    const profile = useCustomerProfile()


    if (!user) {

        return <Navigate to="/login" replace />
    }


    if (
        profile.isError ||
        profile.fetchStatus === 'paused'
    ) {

        return (
            <div className="
                flex min-h-screen items-center
                justify-center p-6
            ">

                <div className="
                    w-full max-w-md space-y-4
                    rounded-xl bg-white p-8 text-center
                ">

                    <h1 className="text-xl font-semibold">
                        Unable to verify your profile
                    </h1>

                    <p className="text-sm text-slate-500">
                        Please check your connection and try again.
                    </p>

                    <button
                        type="button"
                        onClick={() => void profile.refetch()}
                        disabled={profile.isFetching}
                        className="
                            w-full rounded-lg bg-blue-600
                            px-4 py-3 text-white
                            disabled:opacity-50
                        "
                    >
                        Try again
                    </button>

                    <button
                        type="button"
                        onClick={signOut}
                        className="text-sm text-slate-600"
                    >
                        Log out
                    </button>

                </div>

            </div>
        )
    }


    if (profile.isPending) {

        return (
            <div
                role="status"
                className="
                    flex min-h-screen items-center
                    justify-center text-slate-600
                "
            >
                Checking customer profile...
            </div>
        )
    }


    if (profile.data === null) {

        return <ProfileOnboardingPage />
    }


    return <Outlet />
}
