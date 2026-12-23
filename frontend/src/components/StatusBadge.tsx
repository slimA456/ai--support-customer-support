interface StatusBadgeProps {

    status: string
}


function getStatusClasses(status: string) {

    switch (status.toLowerCase()) {

        case 'delivered':
        case 'completed':
        case 'resolved':

            return 'bg-emerald-100 text-emerald-800'

        case 'pending':
        case 'processing':

            return 'bg-amber-100 text-amber-800'

        case 'open':
        case 'shipped':

            return 'bg-blue-100 text-blue-800'

        case 'cancelled':
        case 'rejected':

            return 'bg-red-100 text-red-700'

        default:

            return 'bg-slate-100 text-slate-700'
    }
}


export default function StatusBadge({

    status

}: StatusBadgeProps) {

    return (
        <span className={`
            inline-flex rounded-full
            px-3 py-1 text-xs
            font-medium capitalize
            ${getStatusClasses(status)}
        `}>

            {status}

        </span>
    )
}
