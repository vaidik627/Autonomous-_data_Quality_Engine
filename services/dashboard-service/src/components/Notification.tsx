import toast, { Toaster } from 'react-hot-toast'

// Toast notification helpers
export const notify = {
    success: (message: string) => {
        toast.success(message, {
            duration: 4000,
            position: 'top-right',
            style: {
                background: 'var(--color-bg-secondary)',
                color: 'var(--color-text-primary)',
                border: '1px solid var(--color-success)',
            },
        })
    },

    error: (message: string) => {
        toast.error(message, {
            duration: 5000,
            position: 'top-right',
            style: {
                background: 'var(--color-bg-secondary)',
                color: 'var(--color-text-primary)',
                border: '1px solid var(--color-error)',
            },
        })
    },

    loading: (message: string) => {
        return toast.loading(message, {
            position: 'top-right',
            style: {
                background: 'var(--color-bg-secondary)',
                color: 'var(--color-text-primary)',
                border: '1px solid var(--color-primary)',
            },
        })
    },

    dismiss: (toastId: string) => {
        toast.dismiss(toastId)
    },
}

// Toaster component to be added to App
export const NotificationToaster = () => {
    return <Toaster />
}

export default notify
