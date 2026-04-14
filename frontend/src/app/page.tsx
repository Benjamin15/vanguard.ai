import { redirect } from 'next/navigation';

export default function Home() {
  // Par défaut, on redirige vers Radar qui est la vue principale
  redirect('/radar');
}
