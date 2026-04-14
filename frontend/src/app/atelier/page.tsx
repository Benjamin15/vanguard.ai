"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Compass, Calendar, Cpu, Lightbulb, Star, ExternalLink, Activity } from "lucide-react";
import { format } from "date-fns";
import { fr } from "date-fns/locale";
import clsx from "clsx";

type ArxivPaper = {
  title: string;
  summary: string;
  authors: { name: string }[];
  published_at: string;
  url: string;
  implementation_score: number;
  compute_requirements: string;
  contribution_opportunity: string;
};

// Component for the Score Gauge
function ScoreGauge({ score }: { score: number }) {
  const getScoreColor = () => {
    if (score >= 80) return "text-green-500 bg-green-500/10 border-green-500/20";
    if (score >= 50) return "text-yellow-500 bg-yellow-500/10 border-yellow-500/20";
    return "text-red-500 bg-red-500/10 border-red-500/20";
  };

  return (
    <div className={clsx("flex items-center gap-2 px-3 py-1.5 rounded-full border", getScoreColor())}>
      <Activity className="w-4 h-4" />
      <span className="font-bold">{score}/100</span>
    </div>
  );
}

export default function AtelierPage() {
  const queryClient = useQueryClient();

  const { data: papers = [], isLoading, isError } = useQuery({
    queryKey: ["papers"],
    queryFn: async () => {
      const res = await fetch("/api/papers");
      if (!res.ok) throw new Error("Erreur réseau");
      return res.json() as Promise<ArxivPaper[]>;
    },
  });

  const favoriteMutation = useMutation({
    mutationFn: async (paper: ArxivPaper) => {
      const payload = { id: paper.url, type: "paper", data: paper };
      const res = await fetch("/api/favorites", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error("Erreur");
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["favorites"] });
    }
  });

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-700 pb-10">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Atelier ArXiv</h1>
        <p className="text-muted">Des algorithmes de pointe, filtrés et évalués par l'IA pour une implémentation simplifiée.</p>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
             <div key={i} className="h-80 bg-white/5 rounded-2xl animate-pulse" />
          ))}
        </div>
      ) : isError ? (
        <div className="p-8 text-center text-red-400 glass-panel">
          Impossible de charger les papiers de recherche.
        </div>
      ) : papers.length === 0 ? (
        <div className="p-8 text-center text-muted glass-panel">
          Aucun papier de recherche disponible sans repository existant.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {papers.map((paper, idx) => (
            <div 
              key={paper.url} 
              className="glass-panel p-6 flex flex-col hover:border-primary/50 transition-colors duration-300 group"
              style={{ animationDelay: `${idx * 100}ms` }}
            >
              {/* Header */}
              <div className="flex justify-between items-start mb-4 gap-4">
                <ScoreGauge score={paper.implementation_score} />
                <button 
                  onClick={() => favoriteMutation.mutate(paper)}
                  className="p-2 rounded-xl bg-white/5 hover:bg-white/10 text-muted hover:text-yellow-400 transition-colors"
                >
                  <Star className="w-5 h-5" />
                </button>
              </div>

              {/* Title & Auth */}
              <h2 className="text-lg font-semibold leading-tight text-white mb-2 line-clamp-2" title={paper.title}>
                {paper.title}
              </h2>
              <div className="flex items-center gap-2 text-sm text-muted mb-4 opacity-80">
                <Calendar className="w-3.5 h-3.5" />
                <span>{format(new Date(paper.published_at), "dd MMM yyyy", { locale: fr })}</span>
                <span>•</span>
                <span className="truncate">{paper.authors.map(a => a.name).join(", ")}</span>
              </div>

              {/* LLM Feedback */}
              <div className="space-y-3 mb-6 flex-1">
                <div className="p-3 rounded-lg bg-black/20 border border-white/5">
                  <div className="text-xs uppercase tracking-wider text-muted font-semibold flex items-center gap-1.5 mb-1.5">
                    <Lightbulb className="w-3.5 h-3.5 text-primary" />
                    Opportunité
                  </div>
                  <p className="text-sm text-foreground/90">{paper.contribution_opportunity}</p>
                </div>
                
                <div className="p-3 rounded-lg bg-black/20 border border-white/5 flex items-center gap-3">
                  <Cpu className="w-5 h-5 text-muted" />
                  <div>
                    <div className="text-xs uppercase tracking-wider text-muted font-semibold">Compute Info</div>
                    <div className="text-sm font-medium">{paper.compute_requirements}</div>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <a 
                href={paper.url} 
                target="_blank" 
                rel="noreferrer"
                className="w-full py-2.5 rounded-lg bg-primary/10 hover:bg-primary/20 text-primary flex items-center justify-center gap-2 text-sm font-semibold transition-colors"
              >
                Consulter sur ArXiv
                <ExternalLink className="w-4 h-4" />
              </a>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
