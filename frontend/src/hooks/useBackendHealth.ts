import { useQuery } from '@tanstack/react-query'

import { getBackendHealth } from '../api/health'

export function useBackendHealth() {

    return useQuery({

        queryKey: ['backend-health'],

        queryFn: ({ signal }) =>
            getBackendHealth(signal),

        staleTime: 0,

        retry: false
    })
}
