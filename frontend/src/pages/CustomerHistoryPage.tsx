import {
    useEffect,
    useState
} from 'react'

import { Link } from 'react-router'

import {
    Search,
    RefreshCw,
    Package,
    Ticket,
    AlertCircle
} from 'lucide-react'

import {
    useCustomerHistory
} from '../hooks/useCustomerHistory'

import StatusBadge from '../components/StatusBadge'
import CreateOrderForm from '../components/CreateOrderForm'



import HistoryPagination from '../components/HistoryPagination'

import type {
    HistoryKind,
    HistoryParameters
} from '../types/history'


interface CustomerHistoryPageProps {

    kind: HistoryKind
}


const PAGE_SIZE = 20


const ORDER_STATUSES = [

    'pending',
    'processing',
    'shipped',
    'delivered',
    'cancelled'
]


const TICKET_STATUSES = [

    'open',
    'resolved',
    'closed'
]


export default function CustomerHistoryPage({

    kind

}: CustomerHistoryPageProps) {

    const isOrders = kind === 'orders'

    const [searchInput, setSearchInput] = useState('')

    const [parameters, setParameters] =
        useState<HistoryParameters>({

            limit: PAGE_SIZE,

            offset: 0,

            q: '',

            status: ''
        })


    const history = useCustomerHistory(

        kind,

        parameters
    )


    useEffect(() => {

        const timeout = window.setTimeout(() => {

            const q = searchInput.trim()

            setParameters(previous => {

                if (previous.q === q) {

                    return previous
                }

                return {

                    ...previous,

                    q,

                    offset: 0
                }
            })

        }, 350)


        return () => {

            window.clearTimeout(timeout)
        }

    }, [searchInput])


    const searchPending =
        searchInput.trim() !== parameters.q


    const statuses = isOrders
        ? ORDER_STATUSES
        : TICKET_STATUSES


    const items = history.data?.items ?? []


    const EmptyIcon = isOrders
        ? Package
        : Ticket


    function changePage(direction: number) {

        setParameters(previous => ({

            ...previous,

            offset: Math.max(

                0,

                previous.offset +
                    direction * previous.limit
            )
        }))
    }


    return (
        <div className="min-w-0 space-y-6">

            <header className="
                flex flex-wrap items-center
                justify-between gap-4
            ">

                <div>

                    <h1 className="
                        text-3xl font-bold
                        tracking-tight text-slate-900
                    ">
                        {
                            isOrders
                                ? 'My Orders'
                                : 'Support Tickets'
                        }
                    </h1>

                    <p className="mt-2 text-slate-500">

                        {
                            isOrders
                                ? 'View your order history and delivery status.'
                                : 'Track your submitted support requests.'
                        }

                    </p>

                </div>


                {!isOrders && (

                    <Link

                        to="/assistant"

                        className="
                            rounded-lg bg-blue-600
                            px-4 py-3 text-sm
                            font-medium text-white
                            hover:bg-blue-700
                        "
                    >

                        Request support

                    </Link>
                )}

            </header>
            {isOrders && (

    <CreateOrderForm

        onCreated={() => {

            setSearchInput('')

            setParameters({

                limit: PAGE_SIZE,

                offset: 0,

                q: '',

                status: ''
            })
        }}
    />
)}


            <section className="
                overflow-hidden rounded-xl
                border border-slate-200
                bg-white shadow-sm
            ">

                <div className="
                    grid grid-cols-[minmax(0,1fr)_auto] items-end sm:flex sm:flex-wrap
                    gap-4 border-b
                    border-slate-200 p-4
                ">


                    <label className="col-span-2 min-w-0 sm:flex-1">

                        <span className="
                            mb-2 block text-sm
                            font-medium text-slate-700
                        ">
                            Search
                        </span>

                        <div className="
                            flex items-center gap-2
                            rounded-lg border
                            border-slate-300 px-3 py-2.5
                            focus-within:border-blue-500
                            focus-within:ring-2
                            focus-within:ring-blue-100
                        ">

                            <Search
                                size={18}
                                className="shrink-0 text-slate-400"
                            />

                            <input

                                type="search"

                                value={searchInput}

                                maxLength={150}

                                onChange={event =>
                                    setSearchInput(event.target.value)
                                }

                                placeholder={
                                    isOrders
                                        ? 'Search products...'
                                        : 'Search complaints...'
                                }

                                className="
                                    min-w-0 w-full
                                    text-sm outline-none
                                "
                            />

                        </div>

                    </label>


                    <label className="min-w-0">

                        <span className="
                            mb-2 block text-sm
                            font-medium text-slate-700
                        ">
                            Status
                        </span>

                        <select

                            value={parameters.status}

                            onChange={event => {

                                const status = event.target.value

                                setParameters(previous => ({

                                    ...previous,

                                    status,

                                    offset: 0
                                }))
                            }}

                            className="
                                w-full max-w-full rounded-lg border
                                border-slate-300
                                bg-white px-3 py-2.5 sm:w-auto
                                text-sm capitalize
                            "
                        >

                            <option value="">
                                All statuses
                            </option>

                            {statuses.map(status => (

                                <option
                                    key={status}
                                    value={status}
                                >
                                    {status}
                                </option>
                            ))}

                        </select>

                    </label>


                    <button

                        type="button"

                        aria-label="Refresh records"

                        disabled={
                            history.isFetching || searchPending
                        }

                        onClick={() => void history.refetch()}

                        className="
                            rounded-lg border
                            border-slate-300 p-2.5
                            hover:bg-slate-100
                            disabled:opacity-50
                        "
                    >

                        <RefreshCw

                            size={19}

                            className={
                                history.isFetching
                                    ? 'animate-spin'
                                    : ''
                            }
                        />

                    </button>

                </div>


                {
                    history.isError ||
                    history.fetchStatus === 'paused'

                    ? (

                        <div
                            role="alert"
                            className="
                                flex min-h-[240px]
                                flex-col items-center
                                justify-center gap-3 p-6
                                text-center
                            "
                        >

                            <AlertCircle
                                size={32}
                                className="text-red-500"
                            />

                            <h2 className="font-semibold">
                                Unable to load records
                            </h2>

                            <p className="text-sm text-slate-500">
                                Check your connection and try again.
                            </p>

                            <button

                                type="button"

                                disabled={history.isFetching}

                                onClick={() => void history.refetch()}

                                className="
                                    rounded-lg bg-blue-600
                                    px-4 py-2 text-sm text-white
                                    disabled:opacity-50
                                "
                            >

                                Try again

                            </button>

                        </div>

                    ) : history.isPending ? (

                        <div
                            role="status"
                            className="space-y-4 p-6"
                        >

                            <p className="text-sm text-slate-500">
                                Loading records...
                            </p>

                            {[1, 2, 3].map(index => (

                                <div

                                    key={index}

                                    aria-hidden="true"

                                    className="
                                        h-12 animate-pulse
                                        rounded-lg bg-slate-100
                                    "
                                />
                            ))}

                        </div>

                    ) : items.length === 0 ? (

                        <div className="
                            flex min-h-[240px]
                            flex-col items-center
                            justify-center gap-3
                            p-6 text-center
                        ">

                            <EmptyIcon
                                size={38}
                                className="text-slate-400"
                            />

                            <h2 className="font-semibold">

                                {parameters.q || parameters.status

                                    ? 'No matching records'

                                    : isOrders

                                        ? 'No orders found'

                                        : 'No support tickets found'}

                            </h2>

                            <p className="text-sm text-slate-500">
                                {
                                    parameters.q || parameters.status

                                        ? 'Try another search or status filter.'

                                        : 'Your records will appear here.'
                                }
                            </p>

                        </div>

                    ) : (

                        <>

                            <div className="
                                divide-y divide-slate-200
                                md:hidden
                            ">

                                {items.map(item => (

                                    <article

                                        key={item.id}

                                        className="
                                            min-w-0 space-y-3
                                            p-4
                                        "
                                    >

                                        <div className="
                                            flex flex-wrap
                                            items-center
                                            justify-between gap-2
                                        ">

                                            <h3 className="
                                                text-sm font-semibold
                                                text-slate-900
                                            ">

                                                {isOrders
                                                    ? 'Order'
                                                    : 'Ticket'} #{item.id}

                                            </h3>

                                            <StatusBadge
                                                status={item.status}
                                            />

                                        </div>


                                        {'order_id' in item && (

                                            <p className="
                                                text-xs text-slate-500
                                            ">

                                                Order #{item.order_id}

                                            </p>
                                        )}


                                        <div>

                                            <p className="
                                                mb-1 text-xs
                                                text-slate-500
                                            ">

                                                {isOrders
                                                    ? 'Product'
                                                    : 'Complaint'}

                                            </p>

                                            <p className="
                                                whitespace-pre-wrap
                                                break-words
                                                text-sm text-slate-800
                                            ">

                                                {'product_name' in item
                                                    ? item.product_name
                                                    : item.complaint}

                                            </p>

                                        </div>

                                    </article>
                                ))}

                            </div>


                        <div className="hidden overflow-x-auto md:block">

                            <table className="
                                w-full min-w-[560px]
                                text-left text-sm
                            ">

                                <caption className="sr-only">
                                    {
                                        isOrders
                                            ? 'Customer orders'
                                            : 'Customer support tickets'
                                    }
                                </caption>

                                <thead className="
                                    border-b
                                    border-slate-200
                                    bg-slate-50
                                    text-slate-600
                                ">

                                    <tr>

                                        <th
                                            scope="col"
                                            className="px-5 py-4"
                                        >
                                            {isOrders ? 'Order ID' : 'Ticket ID'}
                                        </th>

                                        {!isOrders && (

                                            <th
                                                scope="col"
                                                className="px-5 py-4"
                                            >
                                                Order ID
                                            </th>
                                        )}

                                        <th
                                            scope="col"
                                            className="px-5 py-4"
                                        >
                                            {isOrders ? 'Product' : 'Complaint'}
                                        </th>

                                        <th
                                            scope="col"
                                            className="px-5 py-4"
                                        >
                                            Status
                                        </th>

                                    </tr>

                                </thead>


                                <tbody className="
                                    divide-y divide-slate-100
                                ">

                                    {items.map(item => (

                                        <tr

                                            key={item.id}

                                            className="
                                                align-top
                                                hover:bg-slate-50
                                            "
                                        >

                                            <td className="
                                                whitespace-nowrap
                                                px-5 py-4 font-medium
                                            ">
                                                #{item.id}
                                            </td>

                                            {'order_id' in item && (

                                                <td className="
                                                    whitespace-nowrap
                                                    px-5 py-4 text-slate-600
                                                ">
                                                    #{item.order_id}
                                                </td>
                                            )}

                                            <td className="
                                                max-w-sm break-words
                                                whitespace-pre-wrap
                                                px-5 py-4 text-slate-700
                                            ">
                                                {'product_name' in item
                                                    ? item.product_name
                                                    : item.complaint}
                                            </td>

                                            <td className="px-5 py-4">

                                                <StatusBadge
                                                    status={item.status}
                                                />

                                            </td>

                                        </tr>
                                    ))}

                                </tbody>

                            </table>

                        </div>

                        </>
                    )
                }


                {history.isSuccess && (
                    <HistoryPagination

                        offset={parameters.offset}

                        limit={parameters.limit}

                        itemCount={items.length}

                        hasMore={history.data.has_more}

                        disabled={
                            history.isFetching ||
                            searchPending
                        }

                        onPrevious={() => changePage(-1)}

                        onNext={() => changePage(1)}
                    />
                )}

            </section>

        </div>
    )
}
