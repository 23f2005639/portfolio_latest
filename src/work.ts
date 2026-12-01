// The four projects: the home page's Work list and each /work/<slug> page.
// Every claim below comes from the project's README or the resume; keep it that way.

type Clip = { src: string; poster: string; label: string; ratio: string };

export type Project = {
  slug: string;
  name: string;
  href: string;
  text: string;
  stat: string;
  caption: string;
  tags: string;
  clip?: Clip;
  explainer?: Clip; // a ManimGX film (explainers/scenes.py) when the home clip is a screen recording
  accent: string; // the project's own colour, taken from its clip
  ramp?: string[]; // colour stops for the big number (BPIP's heat ramp)
  problem: string;
  how: string[];
  numbers: [string, string][];
  part: string;
  note?: string;
};

export const work: Project[] = [
  {
    slug: "guptchara",
    name: "GUPTCHARA",
    href: "https://github.com/23f2005639/LWB-Exv2",
    text: "A privacy agent that hides faces and private info on screen before an AI agent gets to see it. I designed the agent's architecture and built the custom YOLO model behind the detection.",
    stat: "~92%",
    caption: "custom YOLO accuracy",
    tags: "Custom YOLO · agent architecture · Smart India Hackathon, ISRO PS-171",
    accent: "#f5a623", // the orange of its redaction boxes
    clip: { src: "/guptchara-color.mp4", poster: "/guptchara-color.jpg", ratio: "960 / 478", label: "GUPTCHARA blacking out a face, card numbers and passwords on a demo profile page before the AI agent reads it" },
    explainer: { src: "/guptchara-explainer.mp4", poster: "/guptchara-explainer.jpg", ratio: "16 / 9", label: "Explainer: most browser agents send raw screenshots to a cloud model; GUPTCHARA scans the page in the browser, masks the face, card number, password and PAN, numbers the buttons including one drawn inside a canvas, and sends only the sanitized frame to the agent" },
    problem: "AI browser agents usually stream raw screenshots to a cloud vision model, passwords, bank details, Aadhaar and PAN numbers and faces included. They also miss buttons drawn inside a <canvas>, which have no DOM node to find.",
    how: [
      "Runs as a Chrome and Firefox extension (Manifest V3) with the vision models inside the browser: ONNX Runtime Web on WebGPU, with a WASM fallback.",
      "YOLO finds faces and input boxes; DOM patterns and a Luhn check catch card numbers, passwords, Aadhaar and PAN.",
      "Everything it finds is masked with a badge such as [REDACTED_FACE] before any model sees the frame.",
      "OmniParser (INT8) finds buttons and icons. Their boxes are matched to DOM nodes by overlap (IoU), which also catches buttons drawn inside a canvas.",
      "Each clickable gets a numbered mark the agent clicks by. The agent can run fully on-device (Gemini Nano in Chrome, or Qwen3-VL through Ollama) or get the sanitized frame in the cloud.",
    ],
    numbers: [["~92%", "custom YOLO accuracy"], ["~25 ms", "both detectors on a frame"], ["< 40 MB", "of RAM"], ["180", "automated tests"]],
    part: "I designed the agent's architecture and built the custom YOLO model behind the detection.",
    note: "Built for the Smart India Hackathon, ISRO problem statement PS-171: on-device visual perception for lightweight browser agents.",
  },
  {
    slug: "planto3d",
    name: "PlanTo3D",
    href: "https://github.com/23f2005639/planTo3D",
    text: "Drop in a floor plan PDF and get a furnished 3D house you can walk through in the browser. No AI model, no LLM, just geometry, rules and Blender.",
    stat: "~1.5 min",
    caption: "PDF to walkable house",
    clip: { src: "/planto3d-color.mp4", poster: "/planto3d-color.jpg", ratio: "960 / 574", label: "PlanTo3D walkthrough of a house built from a sample floor plan" },
    explainer: { src: "/planto3d-explainer.mp4", poster: "/planto3d-explainer.jpg", ratio: "16 / 9", label: "Explainer: a floor plan PDF is read into walls, doors, windows and scale, rooms are filled and named from their labels, furniture is placed by rules, Blender bakes the light, and a viewer walks through the house" },
    tags: "Python · Blender · three.js · Poppler",
    accent: "#e3a869", // the wood of the walkthrough
    problem: "A floor plan exported from CAD already holds every wall, door and window as vector lines. PlanTo3D reads them and builds a furnished house you can walk through in the browser, with no AI model or LLM anywhere in the pipeline.",
    how: [
      "Reads every line, curve and word in the PDF with Poppler (pdftocairo and pdftotext).",
      "Walls are pairs of parallel lines in the heaviest pen. A gap with a swing arc is a door; glass lines inside a wall make a window.",
      "The scale comes from the room sizes written on the plan (like 14'x12'8\"). Rooms come from a flood fill and are named from their labels: BED, KIT, TOI, DRG.",
      "A review page draws what was detected over the PDF, so anything misread can be fixed before building.",
      "Furniture goes in by rules per room type, clear of doors and windows. Blender builds the house and bakes the light into light maps, so the three.js walkthrough runs on any GPU.",
    ],
    numbers: [["~1.5 min", "draft build of one storey"], ["0.88–0.94", "wall precision"], ["0.97–0.99", "wall recall"], ["0", "AI models"]],
    part: "I built it end to end and integrated it into a client's website, where it is in use.",
    note: "The walkthrough works on desktop, on a phone and on VR headsets (WebXR), with a top view, a map, measuring, video recording and a printable quantities sheet.",
  },
  {
    slug: "container-security",
    name: "Container Security",
    href: "https://github.com/23f2005639/Docker_Security_Agent",
    text: "Runs five real attacks against three deliberately weak containers, then four AI agents work out what happened and write a report.",
    stat: "5 attacks",
    caption: "on 3 weak containers",
    tags: "Python · Docker · eBPF · multi-agent",
    accent: "#ff5a4e", // the attack red in its film
    clip: { src: "/container.mp4", poster: "/container.jpg", ratio: "16 / 9", label: "Explainer: an attacker runs five real attacks on a sandbox of containers and the host, then the scanner, monitor and network agents run together and the reporter writes a report" },
    problem: "Container Sentinel is a sandbox for seeing how container attacks really work: it runs real attack techniques against deliberately insecure containers, then has AI agents work out what happened.",
    how: [
      "Three deliberately insecure containers (nginx, Flask and Redis) run on a sandbox network: a privileged container, an exposed Docker socket and an unauthenticated Redis.",
      "A web dashboard triggers five attacks: Docker socket escape, nsenter namespace escape, Redis lateral movement, an authorization bypass and a CVE simulation.",
      "Four agents built on the OpenAI Agents SDK follow each attack. A scanner (Trivy), a monitor (container events) and a network agent run together, then a reporter writes a structured report.",
      "A FastAPI backend runs the attacks and streams the agents' findings to the dashboard over a WebSocket.",
      "Optional kernel-level detection with Falco (eBPF) inside a QEMU virtual machine.",
    ],
    numbers: [["5", "real attack techniques"], ["3", "weak containers"], ["4", "AI agents"], ["1", "structured report"]],
    part: "I built the platform: the sandbox, the attack modules and the agent layer.",
    note: "The sandbox is insecure on purpose: privileged containers, an exposed Docker socket, unauthenticated Redis. Run it only on a dedicated machine or VM.",
  },
  {
    slug: "parking-hotspots",
    name: "Parking hotspots",
    href: "https://github.com/23f2005639/parking_violation_system",
    text: "Predicts where illegal parking piles up across 7,814 zones in Bengaluru, so enforcement knows where to go.",
    stat: "2.83",
    caption: "validation RMSE",
    tags: "PyTorch · FastAPI · React · Poisson loss",
    accent: "#ff9f1c",
    ramp: ["#3a6fd8", "#ffd60a", "#ff9f1c", "#ff4d4d"], // its severity ramp, low to critical
    clip: { src: "/parking.mp4", poster: "/parking.jpg", ratio: "16 / 9", label: "Explainer: each city grid cell gets a learned embedding plus time inputs, a network predicts violations per hour, then a day plays through with peak hours tripling the impact and patrols sent to the top hotspots" },
    problem: "Illegal parking in Bengaluru adds to traffic gridlock, and enforcement has limited patrols to send. BPIP (Bengaluru Parking Intelligence Platform) predicts, hour by hour, where illegal parking will pile up.",
    how: [
      "The city is split into 7,814 grid cells, and each cell learns its own 32-number embedding.",
      "Seven time inputs join it: the hour as sine and cosine, the day of the week, a weekend flag, and the cell's historical mean and spread.",
      "A fusion network (GELU, batch norm, dropout) ends in a softplus so counts stay positive. It is trained with Poisson loss on historical parking citations, against a LightGBM baseline.",
      "Peak hours (8–11 am and 5–8 pm) triple the predicted count into a congestion impact score.",
      "A React and Leaflet dashboard maps the hotspots and plans enforcement: patrol and towing dispatch to the top hotspots, a dynamic parking tariff advisor and shift sizing.",
    ],
    numbers: [["2.83", "validation RMSE"], ["1.59", "validation MAE"], ["7,814", "grid zones"], ["×3", "peak-hour impact"]],
    part: "I built the full stack: the model, the FastAPI backend and the dashboard.",
  },
];
