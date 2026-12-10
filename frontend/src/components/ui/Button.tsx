import type { ButtonHTMLAttributes, ReactNode } from "react";

type ButtonVariant = "primary" | "secondary" | "outline" | "danger" | "ghost";
type ButtonSize = "sm" | "md" | "lg";

export type ButtonProps = {
    children: ReactNode;
    variant?: ButtonVariant;
    size?: ButtonSize;
    href?: string;
    isLoading?: boolean;
    className?: string;
} & ButtonHTMLAttributes<HTMLButtonElement>;

export function Button({
    children,
    variant = "primary",
    size = "md",
    href,
    isLoading = false,
    className = "",
    disabled,
    ...props
}: ButtonProps) {
    const baseClass =
        "inline-flex items-center justify-center font-medium transition-all duration-200 ease-in-out rounded-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500/40 disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98]";

    const variantClasses: Record<ButtonVariant, string> = {
        primary:
            "bg-blue-600 text-white hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 shadow-sm shadow-blue-500/20",
        secondary:
            "bg-slate-900 text-white hover:bg-slate-800 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white shadow-sm",
        outline:
            "border border-slate-200 dark:border-slate-800 bg-white/50 dark:bg-slate-900/50 text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/80 backdrop-blur-sm",
        danger:
            "bg-red-600 text-white hover:bg-red-700 dark:bg-red-500 dark:hover:bg-red-600 shadow-sm shadow-red-500/20",
        ghost:
            "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-slate-100",
    };

    const sizeClasses: Record<ButtonSize, string> = {
        sm: "px-3 py-1.5 text-xs font-semibold gap-1.5",
        md: "px-4 py-2 text-sm gap-2",
        lg: "px-5 py-2.5 text-base gap-2.5",
    };

    const fullClassName = `${baseClass} ${variantClasses[variant]} ${sizeClasses[size]} ${className}`.trim();

    const spinner = (
        <svg
            className="animate-spin h-4 w-4 shrink-0 text-current"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
            aria-hidden="true"
        >
            <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
            />
            <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
        </svg>
    );

    if (href) {
        return (
            <a href={href} className={fullClassName}>
                {isLoading ? spinner : null}
                {children}
            </a>
        );
    }

    return (
        <button
            type="button"
            disabled={disabled || isLoading}
            aria-busy={isLoading}
            className={fullClassName}
            {...props}
        >
            {isLoading ? spinner : null}
            {children}
        </button>
    );
}
