import { useRoute } from "./lib/router";
import { Drill } from "./pages/Drill";
import { Home } from "./pages/Home";
import { Inbox } from "./pages/Inbox";
import { PatternPage } from "./pages/PatternPage";
import { ProblemPage } from "./pages/ProblemPage";
import { ReviewPage } from "./pages/ReviewPage";
import { Settings } from "./pages/Settings";
import { Today } from "./pages/Today";
import { SdCasePage, SdConceptPage } from "./pages/SdPages";

export function App() {
  const route = useRoute();
  switch (route.name) {
    case "problem": return <ProblemPage id={route.id} />;
    case "pattern": return <PatternPage id={route.id} />;
    case "settings": return <Settings />;
    case "today": return <Today />;
    case "review": return <ReviewPage id={route.id} format={route.format} />;
    case "drill": return <Drill pattern={route.pattern} />;
    case "inbox": return <Inbox />;
    case "sd-concept": return <SdConceptPage id={route.id} />;
    case "sd-case": return <SdCasePage id={route.id} />;
    default: return <Home track={route.name === "home" ? route.track : undefined} />;
  }
}
