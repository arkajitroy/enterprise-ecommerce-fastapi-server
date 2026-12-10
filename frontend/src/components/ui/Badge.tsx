import type { ReactNode } from "react";

type BadgeVariant = "neutral" | "success" | "warning" | "danger" | "info";

export type BadgeProps = {
    children: ReactNode;
    variant?: BadgeVariant;
    dot?: boolean;
    className?: string;
};

export function Badge({ children, variant = "neutral", dot = false, className = "" }: BadgeProps) {
    const variantClasses: Record<BadgeVariant, { container: string; dot: string }> = {
        neutral: {
            container: "bg-slate-100 dark:bg-slate-800/70 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700/60",
            dot: "bg-slate-500",
        },
        success: {
            container: "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800/60",
            dot: "bg-emerald-500",
        },
        warning: {
            container: "bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800/60",
            dot: "bg-amber-500",
        },
        danger: {
            container: "bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800/60",
            dot: "bg-rose-500",
        },
        info: {
            container: "bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800/60",
            dot: "bg-blue-500",
        },
    };

    const currentVariant = variantClasses[variant];

    return (
        <span
            className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold backdrop-blur-sm transition-colors ${currentVariant.container} ${className}`.trim()}
        >
            {dot && (
                <span className={`h-1.5 w-1.5 rounded-full ${currentVariant.dot}`} aria-hidden="true" />
            )}
            {children}
        </span>
    );
}
