import { useRoute } from "./lib/router";
import { Drill } from "./pages/Drill";
import { Home } from "./pages/Home";
import { Inbox } from "./pages/Inbox";
import { PatternPage } from "./pages/PatternPage";
import { ProblemPage } from "./pages/ProblemPage";
import { ReviewPage } from "./pages/ReviewPage";
import { Settings } from "./pages/Settings";
import { MockInterviewPage, MockPickerPage } from "./pages/MockInterview";
import { StatsPage } from "./pages/Stats";
import { Today } from "./pages/Today";
import { MixedPage } from "./pages/Mixed";
import { CheatSheetPage } from "./pages/CheatSheet";
import { SdCasePage, SdConceptPage } from "./pages/SdPages";
import { SdPracticePage, SdReviewPage } from "./pages/SdReview";
import { SdMockPage, SdWorksheetPage } from "./pages/SdPractice";

export function App() {
  const route = useRoute();
  switch (route.name) {
    case "problem": return <ProblemPage id={route.id} />;
    case "pattern": return <PatternPage id={route.id} />;
    case "settings": return <Settings />;
    case "mock-picker": return <MockPickerPage />;
    case "stats": return <StatsPage />;
    case "mock": return <MockInterviewPage id={route.id} minutes={route.minutes} />;
    case "today": return <Today />;
    case "review": return <ReviewPage id={route.id} format={route.format} />;
    case "drill": return <Drill pattern={route.pattern} />;
    case "inbox": return <Inbox />;
    case "mixed": return <MixedPage />;
    case "cheatsheet": return <CheatSheetPage />;
    case "sd-concept": return <SdConceptPage id={route.id} />;
    case "sd-case": return <SdCasePage id={route.id} />;
    case "sd-review": return <SdReviewPage kind={route.kind} id={route.id} format={route.format} />;
    case "sd-practice": return <SdPracticePage />;
    case "sd-worksheet": return <SdWorksheetPage id={route.id} />;
    case "sd-mock": return <SdMockPage id={route.id} />;
    default: return <Home track={route.name === "home" ? route.track : undefined} />;
  }
}
