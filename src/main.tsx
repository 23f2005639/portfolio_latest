import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@/index.css";
import App from "@/App";
import ProjectPage from "@/ProjectPage";
import { work } from "@/work";

// /work/<slug> is a project page (vercel.json sends it to index.html); anything else is the home page
const slug = location.pathname.match(/^\/work\/([\w-]+)\/?$/)?.[1];
const project = work.find((p) => p.slug === slug);

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {project ? <ProjectPage project={project} /> : <App />}
  </StrictMode>,
);
