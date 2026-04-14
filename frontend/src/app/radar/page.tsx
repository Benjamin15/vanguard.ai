"use client";

import { useQuery } from "@tanstack/react-query";
import { format } from "date-fns";
import { fr } from "date-fns/locale";
import {
  createColumnHelper,
  flexRender,
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
  SortingState,
} from "@tanstack/react-table";
import { useState } from "react";
import { ArrowUpDown, ArrowUp, ArrowDown, ExternalLink, Star, Code2, AlertCircle, GitFork, CalendarPlus } from "lucide-react";
import clsx from "clsx";

type GithubProject = {
  repo_name: string;
  owner: string;
  description: string;
  stars: number;
  forks: number;
  language: string;
  suggested_issue: string | null;
  url: string;
  growth_velocity: number;
  good_first_issues: number;
  created_at: string;
  updated_at: string;
};

const columnHelper = createColumnHelper<GithubProject>();

const columns = [
  columnHelper.accessor("repo_name", {
    header: "Projet",
    cell: (info) => (
      <div className="flex flex-col gap-0.5 min-w-[10rem]">
        <div className="font-semibold text-white flex items-center gap-2">
          <span className="truncate max-w-[8rem] xl:max-w-[12rem]">{info.getValue()}</span>
          <a href={info.row.original.url} target="_blank" rel="noreferrer" className="text-muted hover:text-primary transition-colors flex-shrink-0">
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
        <div className="text-xs text-muted">{info.row.original.owner}</div>
        <div className="max-w-[10rem] xl:max-w-[16rem] truncate text-xs text-muted/60 mt-1" title={info.row.original.description}>
          {info.row.original.description || <span className="italic opacity-50">Aucune description</span>}
        </div>
      </div>
    ),
  }),

  columnHelper.accessor("language", {
    header: "Stack",
    cell: (info) => (
      <div className="flex items-center gap-1.5 text-sm">
        <Code2 className="w-4 h-4 text-primary" />
        {info.getValue() || "N/A"}
      </div>
    ),
  }),
  columnHelper.accessor("stars", {
    header: "Stars",
    cell: (info) => (
      <div className="flex flex-col gap-1">
        <div className="flex items-center gap-1.5 font-medium">
          <Star className="w-4 h-4 text-yellow-500 fill-yellow-500/20" />
          {info.getValue().toLocaleString()}
        </div>
        <div className="flex items-center gap-1.5 text-xs text-muted">
          <GitFork className="w-3.5 h-3.5" />
          {info.row.original.forks.toLocaleString()} forks
        </div>
      </div>
    ),
  }),
  columnHelper.accessor("growth_velocity", {
    header: "Vélocité",
    cell: (info) => (
      <div className="flex items-center gap-2">
        <div className="w-16 h-2 bg-white/5 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-primary to-blue-500 transition-all rounded-full" 
            style={{ width: `${Math.min(100, Math.max(5, (info.getValue() / 100) * 100))}%` }}
          />
        </div>
        <span className="text-sm font-medium">+{info.getValue().toFixed(1)}/j</span>
      </div>
    ),
  }),
  columnHelper.accessor("good_first_issues", {
    header: "Opportunité",
    cell: (info) => {
      const issues = info.getValue();
      const suggestion = info.row.original.suggested_issue;
      if (issues === 0 && !suggestion) return <span className="text-sm text-muted italic">Aucune</span>;
      return (
        <div className="flex flex-col gap-2 max-w-[12rem] xl:max-w-[16rem]">
          {issues > 0 && (
            <div>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-green-500/10 text-green-400 text-xs font-medium border border-green-500/20">
                <AlertCircle className="w-3.5 h-3.5" />
                {issues} Open Issue{issues > 1 ? "s" : ""}
              </span>
            </div>
          )}
          {suggestion && (
            <div className="text-xs text-muted leading-relaxed border-l-2 border-primary/30 pl-2">
              <span className="font-medium text-white/70 block mb-0.5">Suggestion :</span>
              <span className="line-clamp-2" title={suggestion}>{suggestion}</span>
            </div>
          )}
        </div>
      );
    },
  }),
  columnHelper.accessor("updated_at", {
    header: "Mise à jour",
    cell: (info) => (
      <div className="text-sm text-muted whitespace-nowrap">
        {format(new Date(info.getValue()), "dd MMM yyyy", { locale: fr })}
      </div>
    ),
  }),
  columnHelper.accessor("created_at", {
    header: "Création",
    cell: (info) => (
      <div className="text-sm text-muted whitespace-nowrap">
        {format(new Date(info.getValue()), "dd MMM yyyy", { locale: fr })}
      </div>
    ),
  }),
];

export default function RadarPage() {
  const [sorting, setSorting] = useState<SortingState>([
    { id: "growth_velocity", desc: true }
  ]);

  const { data: projects = [], isLoading, isError } = useQuery({
    queryKey: ["projects"],
    queryFn: async () => {
      const res = await fetch("/api/projects");
      if (!res.ok) throw new Error("Erreur réseau");
      return res.json() as Promise<GithubProject[]>;
    },
  });

  const table = useReactTable({
    data: projects,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  // Agrégation des forks par propriétaire (pour les projets chargés)
  const forksByAuthor = Object.entries(
    projects.reduce((acc, p) => {
      acc[p.owner] = (acc[p.owner] || 0) + (p.forks || 0);
      return acc;
    }, {} as Record<string, number>)
  ).sort((a, b) => b[1] - a[1]);

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-700 pb-10">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Radar GitHub</h1>
        <p className="text-muted">Découvrez les dépôts open source IA émergents avec une forte traction.</p>
      </div>

      {!isLoading && !isError && forksByAuthor.length > 0 && (
        <div className="flex flex-wrap gap-3">
          <span className="text-sm font-medium text-muted flex items-center pr-2">Total Forks par compte :</span>
          {forksByAuthor.map(([author, totalForks]) => (
            <div key={author} className="flex items-center gap-2 px-3 py-1.5 rounded-lg glass-panel text-sm transition-transform hover:scale-105">
              <span className="font-semibold text-white">{author}</span>
              <span className="text-blue-400 flex items-center gap-1 font-medium bg-blue-500/10 px-1.5 py-0.5 rounded-md">
                <GitFork className="w-3.5 h-3.5" />
                {totalForks.toLocaleString()}
              </span>
            </div>
          ))}
        </div>
      )}

      <div className="glass-panel overflow-hidden">
        {isLoading ? (
          <div className="p-8 flex flex-col gap-4">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-16 bg-white/5 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : isError ? (
          <div className="p-8 text-center text-red-400">
            Impossible de charger les projets. Vérifiez que l'API est lancée.
          </div>
        ) : projects.length === 0 ? (
          <div className="p-8 text-center text-muted">
            Aucun projet trouvé. Vérifiez que le worker d'ingestion a bien tourné.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                {table.getHeaderGroups().map((headerGroup) => (
                  <tr key={headerGroup.id} className="table-header border-b border-white/10">
                    {headerGroup.headers.map((header) => {
                      const isSorted = header.column.getIsSorted();
                      return (
                        <th 
                          key={header.id} 
                          className={clsx(
                            "px-2 py-3 text-xs xl:text-sm font-medium text-muted uppercase tracking-wider whitespace-nowrap",
                            header.column.getCanSort() && "cursor-pointer hover:text-white transition-colors select-none"
                          )}
                          onClick={header.column.getToggleSortingHandler()}
                        >
                          <div className="flex items-center gap-2">
                            {flexRender(header.column.columnDef.header, header.getContext())}
                            {header.column.getCanSort() && (
                              <span className="flex items-center text-white/40">
                                {isSorted === "asc" ? <ArrowUp className="w-4 h-4 text-primary" /> :
                                 isSorted === "desc" ? <ArrowDown className="w-4 h-4 text-primary" /> : 
                                 <ArrowUpDown className="w-4 h-4" />}
                              </span>
                            )}
                          </div>
                        </th>
                      );
                    })}
                  </tr>
                ))}
              </thead>
              <tbody className="divide-y divide-white/5">
                {table.getRowModel().rows.map((row) => (
                  <tr key={row.id} className="hover:bg-white/5 transition-colors group">
                    {row.getVisibleCells().map((cell) => (
                      <td key={cell.id} className="px-2 py-3 relative">
                        {flexRender(cell.column.columnDef.cell, cell.getContext())}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
