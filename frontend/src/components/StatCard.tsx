import { clsx } from "clsx";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  trend?: { value: number; label: string };
  color?: "blue" | "green" | "amber" | "red" | "purple";
}

const colorMap = {
  blue: "bg-blue-50 text-blue-700 border-blue-200",
  green: "bg-emerald-50 text-emerald-700 border-emerald-200",
  amber: "bg-amber-50 text-amber-700 border-amber-200",
  red: "bg-red-50 text-red-700 border-red-200",
  purple: "bg-purple-50 text-purple-700 border-purple-200",
};

export default function StatCard({
  title,
  value,
  subtitle,
  trend,
  color = "blue",
}: StatCardProps) {
  return (
    <div
      className={clsx(
        "rounded-xl border p-6 transition-shadow hover:shadow-md",
        colorMap[color]
      )}
    >
      <p className="text-sm font-medium opacity-80">{title}</p>
      <p className="mt-2 text-3xl font-bold">{value}</p>
      {subtitle && <p className="mt-1 text-sm opacity-70">{subtitle}</p>}
      {trend && (
        <p
          className={clsx(
            "mt-2 text-xs font-medium",
            trend.value >= 0 ? "text-emerald-600" : "text-red-600"
          )}
        >
          {trend.value >= 0 ? "+" : ""}
          {trend.value}% {trend.label}
        </p>
      )}
    </div>
  );
}
