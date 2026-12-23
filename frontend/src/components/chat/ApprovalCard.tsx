import {
    ShieldCheck,
    CheckCircle2,
    XCircle,
    LoaderCircle,
    AlertCircle
} from 'lucide-react'

import { useApproval } from '../../hooks/useApproval'

import type {
    PendingApproval
} from '../../types/chat'


interface ApprovalCardProps {

    conversationId: string

    approval: PendingApproval
}


export default function ApprovalCard({

    conversationId,

    approval

}: ApprovalCardProps) {

    const {
        result,
        isExpired,
        isSubmitting,
        attemptedDecision,
        error,
        submitDecision
    } = useApproval(
        conversationId,
        approval.approval_id
    )


    const status = isExpired
        ? 'expired'
        : result?.status ?? 'pending'


    return (
        <section className={`
            space-y-4 rounded-xl border p-4
            ${
                status === 'completed'
                    ? 'border-emerald-200 bg-emerald-50'
                    : status === 'rejected'
                        ? 'border-slate-200 bg-slate-50'
                        : 'border-amber-200 bg-amber-50'
            }
        `}>

            <div className="
                flex flex-wrap items-center
                justify-between gap-2
            ">

                <h3 className="
                    flex items-center gap-2
                    text-sm font-semibold
                ">

                    <ShieldCheck
                        size={20}
                        aria-hidden="true"
                    />

                    Support ticket request

                </h3>


                <span className={`
                    rounded-full px-2.5 py-1
                    text-xs font-medium
                    ${
                        status === 'completed'
                            ? 'bg-emerald-100 text-emerald-800'
                            : status === 'rejected'
                                ? 'bg-slate-200 text-slate-700'
                                : 'bg-amber-100 text-amber-800'
                    }
                `}>
                    {
                        status === 'completed'
                            ? 'Completed'
                            : status === 'rejected'
                                ? 'Rejected'
                                : status === 'expired'
                                    ? 'Expired'
                                    : 'Pending'
                    }
                </span>

            </div>


            <dl className="space-y-3 text-sm">

                <div>

                    <dt className="text-slate-500">
                        Order ID
                    </dt>

                    <dd className="mt-1 font-medium">
                        #{approval.order_id}
                    </dd>

                </div>

                <div>

                    <dt className="text-slate-500">
                        Complaint
                    </dt>

                    <dd className="
                        mt-1 whitespace-pre-wrap
                        break-words text-slate-800
                    ">
                        {approval.complaint}
                    </dd>

                </div>

            </dl>


            {result?.status === 'completed' && (

                <div
                    role="status"
                    className="
                        flex items-start gap-2
                        rounded-lg bg-white p-3
                        text-sm text-emerald-700
                    "
                >

                    <CheckCircle2
                        size={20}
                        className="shrink-0"
                    />

                    <div>

                        <p className="font-semibold">
                            Support ticket confirmed
                        </p>

                        <p className="mt-1">
                            Ticket ID: #{result.ticket_id}
                        </p>

                    </div>

                </div>
            )}


            {result?.status === 'rejected' && (

                <div
                    role="status"
                    className="
                        flex items-center gap-2
                        rounded-lg bg-white p-3
                        text-sm text-slate-700
                    "
                >

                    <XCircle
                        size={20}
                        className="shrink-0"
                    />

                    Request rejected. No ticket was created
                    by this approval request.

                </div>
            )}


            {isExpired && (

                <div
                    role="status"
                    className="
                        flex items-start gap-2
                        rounded-lg bg-white p-3
                        text-sm text-slate-700
                    "
                >

                    <AlertCircle
                        size={20}
                        className="shrink-0 text-amber-600"
                    />

                    <div>

                        <p className="font-semibold">
                            Approval expired
                        </p>

                        <p className="mt-1">
                            This approval is no longer valid.
                            Ask the assistant to prepare
                            a new support request.
                        </p>

                    </div>

                </div>
            )}


            {!result && !isExpired && (

                <div className="space-y-3">

                    {!error && !isSubmitting && (

                        <p className="text-xs text-slate-600">
                            Review this request before making
                            your decision.
                        </p>
                    )}


                    {error && (

                        <div
                            role="alert"
                            className="
                                flex items-start gap-2
                                rounded-lg border
                                border-red-200 bg-red-50
                                p-3 text-xs text-red-700
                            "
                        >

                            <AlertCircle
                                size={17}
                                className="shrink-0"
                            />

                            {error}

                        </div>
                    )}


                    <div className="
                        grid gap-3 sm:grid-cols-2
                    ">

                        <button

                            type="button"

                            disabled={
                                isSubmitting ||
                                attemptedDecision === true
                            }

                            onClick={() =>
                                void submitDecision(false)
                            }

                            className="
                                rounded-lg border
                                border-slate-300 bg-white
                                px-4 py-2.5 text-sm
                                font-medium text-slate-700
                                hover:bg-slate-100
                                disabled:cursor-not-allowed
                                disabled:opacity-50
                            "
                        >

                            {error && attemptedDecision === false
                                ? 'Retry rejection'
                                : 'Reject'}

                        </button>


                        <button

                            type="button"

                            disabled={
                                isSubmitting ||
                                attemptedDecision === false
                            }

                            onClick={() =>
                                void submitDecision(true)
                            }

                            className="
                                rounded-lg bg-emerald-600
                                px-4 py-2.5 text-sm
                                font-medium text-white
                                hover:bg-emerald-700
                                disabled:cursor-not-allowed
                                disabled:opacity-50
                            "
                        >

                            {error && attemptedDecision === true
                                ? 'Retry approval'
                                : 'Approve ticket'}

                        </button>

                    </div>


                    {isSubmitting && (

                        <div
                            role="status"
                            className="
                                flex items-center gap-2
                                text-sm text-slate-600
                            "
                        >

                            <LoaderCircle
                                size={17}
                                className="animate-spin"
                            />

                            Processing your decision...

                        </div>
                    )}

                </div>
            )}

        </section>
    )
}
