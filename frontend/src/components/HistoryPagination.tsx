import {
    ChevronLeft,
    ChevronRight
} from 'lucide-react'


interface HistoryPaginationProps {

    offset: number

    limit: number

    itemCount: number

    hasMore: boolean

    disabled: boolean

    onPrevious: () => void

    onNext: () => void
}


export default function HistoryPagination({

    offset,

    limit,

    itemCount,

    hasMore,

    disabled,

    onPrevious,

    onNext

}: HistoryPaginationProps) {

    const page = Math.floor(offset / limit) + 1


    return (
        <footer className="
            flex flex-wrap items-center
            justify-between gap-4
            border-t border-slate-200 p-4
        ">

            <div className="text-sm text-slate-500">

                <p>Page {page}</p>

                <p className="text-xs">

                    {
                        itemCount > 0

                            ? `Showing ${offset + 1}-${offset + itemCount}`

                            : 'No records on this page'
                    }

                </p>

            </div>


            <div className="flex gap-2">

                <button

                    type="button"

                    onClick={onPrevious}

                    disabled={
                        disabled || offset === 0
                    }

                    className="
                        inline-flex items-center gap-1
                        rounded-lg border border-slate-300
                        px-3 py-2 text-sm
                        hover:bg-slate-100
                        disabled:cursor-not-allowed
                        disabled:opacity-40
                    "
                >

                    <ChevronLeft size={16} />

                    Previous

                </button>


                <button

                    type="button"

                    onClick={onNext}

                    disabled={
                        disabled || !hasMore
                    }

                    className="
                        inline-flex items-center gap-1
                        rounded-lg border border-slate-300
                        px-3 py-2 text-sm
                        hover:bg-slate-100
                        disabled:cursor-not-allowed
                        disabled:opacity-40
                    "
                >

                    Next

                    <ChevronRight size={16} />

                </button>

            </div>

        </footer>
    )
}
