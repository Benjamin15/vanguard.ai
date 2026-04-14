"use client";

import { useQuery } from "@tanstack/react-query";
import { Bookmark, FileText, Github } from "lucide-react";
import clsx from "clsx";

type FavoriteItem = {
  id: string;
  type: "project" | "paper";
  data: any;
};

export default function FavoritesPage() {
  const { data: favorites = [], isLoading } = useQuery({
    queryKey: ["favorites"],
    queryFn: async () => {
      const res = await fetch("/api/favorites");
      if (!res.ok) throw new Error("Erreur");
      return res.json() as Promise<FavoriteItem[]>;
    },
  });

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-700 pb-10">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Vos Favoris</h1>
        <p className="text-muted">Retrouvez les projets GitHub et les algorithmes ArXiv que vous avez sauvegardés.</p>
      </div>

      {isLoading ? (
        <div className="p-8 text-center text-muted glass-panel">Chargement...</div>
      ) : favorites.length === 0 ? (
        <div className="p-12 text-center text-muted glass-panel border-dashed flex flex-col items-center justify-center">
          <Bookmark className="w-12 h-12 text-muted/30 mb-4" />
          <h3 className="text-lg font-medium text-white mb-2">Aucun favori pour le moment</h3>
          <p className="max-w-sm">Parcourez le Radar ou l'Atelier pour ajouter des cibles techniques intéressantes.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {favorites.map((fav) => (
            <div key={fav.id} className="glass-panel p-5 flex items-start gap-4 hover:bg-white/5 transition-colors">
              <div className={clsx("p-3 rounded-xl", fav.type === "project" ? "bg-blue-500/10 text-blue-400" : "bg-primary/10 text-primary")}>
                {fav.type === "project" ? <Github className="w-6 h-6" /> : <FileText className="w-6 h-6" />}
              </div>
              <div className="flex-1">
                <div className="text-xs uppercase tracking-wider text-muted font-bold mb-1">
                  {fav.type === "project" ? "GitHub Repository" : "ArXiv Paper"}
                </div>
                <h3 className="text-lg font-semibold text-white truncate max-w-[15rem] md:max-w-xs" title={fav.data.title || fav.data.repo_name}>
                  {fav.data.title || fav.data.repo_name}
                </h3>
                <p className="text-sm text-muted line-clamp-2 mt-1">
                  {fav.data.summary || fav.data.description}
                </p>
                <a href={fav.id} target="_blank" rel="noreferrer" className="text-sm font-medium text-primary hover:underline inline-block mt-3">
                  Ouvrir le lien →
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
