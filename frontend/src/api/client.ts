const API_BASE_URL = '/api'


export class ApiError extends Error {

    readonly status: number
    readonly requestId: string | null
    readonly detail: string | null

    constructor(
        status: number,
        message: string,
        requestId: string | null = null,
        detail: string | null = null
    ) {

        super(message)

        this.name = 'ApiError'
        this.status = status
        this.requestId = requestId
        this.detail = detail
    }
}


export async function apiRequest(
    path: `/${string}`,
    options: RequestInit = {}
): Promise<unknown> {

    const headers = new Headers(options.headers)

    headers.set('Accept', 'application/json')

    const response = await fetch(
        `${API_BASE_URL}${path}`,
        {
            cache: 'no-store',
            ...options,
            headers
        }
    )

    if (!response.ok) {

        let detail: string | null = null

        try {

            const body: unknown = await response.json()

            if (
                typeof body === 'object' &&
                body !== null &&
                'detail' in body &&
                typeof body.detail === 'string'
            ) {

                detail = body.detail
            }

        } catch {
            // The response may not contain valid JSON.
        }

        throw new ApiError(
            response.status,
            `API request failed (${response.status})`,
            response.headers.get('X-Request-ID'),
            detail
        )
    }

    if (response.status === 204) {
        return undefined
    }

    const data: unknown = await response.json()

    return data
}
