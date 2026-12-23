import { Link } from 'react-router'

import {
    MessageSquare,
    ArrowRight
} from 'lucide-react'

import BackendStatus from '../components/BackendStatus'

import CustomerProfileCard from '../components/CustomerProfileCard'

import {
    useCustomerProfile
} from '../hooks/useCustomerProfile'


export default function OverviewPage() {

    const { data: profile } = useCustomerProfile()


    if (!profile) {

        return null
    }


    return (
        <div className="space-y-8">

            <header>

                <h1 className="
                    break-words text-3xl font-bold
                    tracking-tight text-slate-900
                ">
                    Welcome back, {profile.name}
                </h1>

                <p className="mt-2 text-slate-500">
                    Manage your account and customer support requests.
                </p>

            </header>


            <div className="grid gap-6 lg:grid-cols-2">

                <CustomerProfileCard profile={profile} />

                <BackendStatus />


                <section className="
                    rounded-xl border border-slate-200
                    bg-white p-6 shadow-sm
                    lg:col-span-2
                ">

                    <MessageSquare
                        className="mb-4 text-blue-600"
                        size={25}
                        aria-hidden="true"
                    />

                    <h2 className="text-lg font-semibold">
                        AI support assistant
                    </h2>

                    <p className="mt-2 text-sm text-slate-500">
                        Get assistance with orders and support requests.
                    </p>

                    <Link
                        to="/assistant"
                        className="
                            mt-6 inline-flex items-center gap-2
                            rounded-lg bg-blue-600 px-4 py-3
                            text-sm font-medium text-white
                            transition-colors hover:bg-blue-700
                        "
                    >
                        Open assistant

                        <ArrowRight
                            size={17}
                            aria-hidden="true"
                        />

                    </Link>

                </section>

            </div>

        </div>
    )
}
