import { z } from 'zod'

import { apiRequest } from './client'

const HealthResponseSchema = z.object({

    message: z.literal(
        'AI Customer Support is running'
    )
})

export type HealthResponse = z.infer<
    typeof HealthResponseSchema
>

export async function getBackendHealth(
    signal?: AbortSignal
): Promise<HealthResponse> {

    const data = await apiRequest('/', {
        signal
    })

    return HealthResponseSchema.parse(data)
}
