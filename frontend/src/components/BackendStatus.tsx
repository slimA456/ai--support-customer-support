import { Activity, RefreshCw } from 'lucide-react'

import { useBackendHealth } from '../hooks/useBackendHealth'

export default function BackendStatus() {

    const {
        isFetching,
        isError,
        isSuccess,
        fetchStatus,
        refetch
    } = useBackendHealth()

    const status = fetchStatus === 'paused'
        ? 'offline'
        : isFetching
            ? 'loading'
            : isError
                ? 'offline'
                : isSuccess
                    ? 'online'
                    : 'loading'

    const labels = {
        loading: 'Checking connection...',
        online: 'Connected',
        offline: 'Connection unavailable'
    }

    return (
        <section className="
            rounded-xl border border-slate-200
            bg-white p-6 shadow-sm
        ">

            <div className="mb-5 flex items-center justify-between">

                <div className="flex items-center gap-3">

                    <Activity
                        size={22}
                        className="text-blue-600"
                    />

                    <h2 className="font-semibold">
                        API connection
                    </h2>

                </div>

                <button
                    type="button"
                    aria-label="Refresh backend connection status"
                    onClick={() => void refetch()}
                    disabled={isFetching}
                    className="
                        rounded-lg p-2 hover:bg-slate-100
                        disabled:opacity-50
                    "
                >
                    <RefreshCw
                        size={19}
                        className={
                            isFetching ? 'animate-spin' : ''
                        }
                    />
                </button>

            </div>

            <div role="status" aria-live="polite">

                <p className={`
                    text-2xl font-bold
                    ${
                        status === 'online'
                            ? 'text-emerald-600'
                            : status === 'offline'
                                ? 'text-red-600'
                                : 'text-slate-600'
                    }
                `}>
                    {labels[status]}
                </p>

                <p className="mt-2 text-sm text-slate-500">
                    FastAPI connectivity check
                </p>

            </div>

        </section>
    )
}
