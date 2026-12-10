import { useRoute } from "./lib/router";
import { Home } from "./pages/Home";
import { PatternPage } from "./pages/PatternPage";
import { ProblemPage } from "./pages/ProblemPage";
import { Settings } from "./pages/Settings";

export function App() {
  const route = useRoute();
  switch (route.name) {
    case "problem": return <ProblemPage id={route.id} />;
    case "pattern": return <PatternPage id={route.id} />;
    case "settings": return <Settings />;
    default: return <Home />;
  }
}
