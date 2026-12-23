import {
    UserRound,
    Mail,
    Hash
} from 'lucide-react'

import type {
    CustomerProfile
} from '../types/registration'


interface CustomerProfileCardProps {

    profile: CustomerProfile
}


export default function CustomerProfileCard({
    profile
}: CustomerProfileCardProps) {

    return (
        <section className="
            rounded-xl border border-slate-200
            bg-white p-6 shadow-sm
        ">

            <div className="mb-6 flex items-center gap-4">

                <div className="
                    flex h-12 w-12 items-center
                    justify-center rounded-xl
                    bg-blue-50 text-blue-600
                ">
                    <UserRound size={24} />
                </div>

                <div>

                    <h2 className="font-semibold">
                        Customer profile
                    </h2>

                    <p className="text-sm text-slate-500">
                        Your account information
                    </p>

                </div>

            </div>

            <dl className="space-y-5">

                <div>

                    <dt className="text-sm text-slate-500">
                        Full name
                    </dt>

                    <dd className="
                        mt-1 break-words font-medium text-slate-900
                    ">
                        {profile.name}
                    </dd>

                </div>

                <div>

                    <dt className="
                        flex items-center gap-2
                        text-sm text-slate-500
                    ">
                        <Mail size={15} aria-hidden="true" />
                        Email address
                    </dt>

                    <dd className="
                        mt-1 break-all font-medium text-slate-900
                    ">
                        {profile.email}
                    </dd>

                </div>

                <div>

                    <dt className="
                        flex items-center gap-2
                        text-sm text-slate-500
                    ">
                        <Hash size={15} aria-hidden="true" />
                        Customer ID
                    </dt>

                    <dd className="mt-1 font-medium text-slate-900">
                        {profile.customer_id}
                    </dd>

                </div>

            </dl>

        </section>
    )
}
