import type { TifoScenario } from "./types";

/**
 * Creative 34-second (850 frames @ 25 fps) silent tactical explainer in Tifo Football style:
 * "THE INVERTED FULL-BACK" — How a 10-meter shift creates a 4v2 Box Midfield
 * and breaks a compact 4-4-2 using Voronoi half-space geometry.
 */
export const INVERTED_FULLBACK_SCENARIO: TifoScenario = {
  id: "tifo_inverted_fullback",
  title: "THE INVERTED FULL-BACK",
  subtitle: "How a 10-meter shift breaks the 4-4-2 with Box Midfield geometry",
  brandTag: "TifoLab",
  fps: 25,
  width: 1920,
  height: 1080,
  introFrames: 75, // 3.0s classic top-down olive chalkboard intro
  totalFrames: 850, // 34.0s total @ 25 fps

  // Smooth Tifo-style isometric camera choreography
  camera: [
    { frame: 75, focusX: 46, focusY: 34, zoom: 1.02 },
    { frame: 245, focusX: 48, focusY: 34, zoom: 1.05 },
    { frame: 300, focusX: 50, focusY: 34, zoom: 1.24 }, // Push into midfield for the Inverted Shift
    { frame: 460, focusX: 54, focusY: 33, zoom: 1.28 }, // Hold on Voronoi overload
    { frame: 635, focusX: 58, focusY: 32, zoom: 1.32 },
    { frame: 700, focusX: 78, focusY: 36, zoom: 1.48 }, // Zoom into final third for progression & goal!
    { frame: 850, focusX: 83, focusY: 35, zoom: 1.48 },
  ],

  // Classic Tifo pitch-dimming spotlights
  spotlights: [
    // Phase 1: Focus on Red build-up & blocked midfield
    { startFrame: 85, endFrame: 245, rect: [6, 8, 66, 60], dimOpacity: 0.56 },
    // Phase 2: Focus on the 3-2-5 Box Midfield shift
    { startFrame: 260, endFrame: 445, rect: [24, 10, 74, 58], dimOpacity: 0.54 },
    // Phase 4: Focus on final-third half-space progression & finish
    { startFrame: 650, endFrame: 840, rect: [48, 4, 105, 64], dimOpacity: 0.52 },
  ],

  // Live D3 Voronoi pitch-control window (Phase 3: Geometric Dilemma)
  voronoiWindow: {
    startFrame: 455,
    endFrame: 635,
    focusPlayerId: "red_10", // Highlights #10's expanding golden pocket!
  },

  goalFlashFrame: 795,

  // Tactical zone overlays (amber Box Midfield + golden Half-Space corridor)
  zones: [
    {
      id: "box_midfield",
      startFrame: 320,
      endFrame: 450,
      points: [
        [43, 21],
        [63, 21],
        [63, 47],
        [43, 47],
      ],
      fill: "rgba(242, 184, 58, 0.34)",
      stroke: "#f2c94c",
      dashed: true,
      label: "4 vs 2 BOX MIDFIELD",
    },
    {
      id: "right_half_space",
      startFrame: 645,
      endFrame: 780,
      points: [
        [62, 42],
        [92, 42],
        [92, 56],
        [62, 56],
      ],
      fill: "rgba(242, 184, 58, 0.30)",
      stroke: "#f2c94c",
      dashed: true,
      label: "HALF-SPACE POCKET",
    },
  ],

  // Hand-drawn RoughJS arrows & blocked passing lanes
  arrows: [
    // Phase 1: Blocked central passes into lone #6
    {
      id: "blocked_pass_1",
      startFrame: 120,
      endFrame: 240,
      from: [26, 26],
      to: [45, 34],
      color: "#e04f44",
      dashed: true,
      blocked: true,
    },
    {
      id: "blocked_pass_2",
      startFrame: 135,
      endFrame: 240,
      from: [26, 42],
      to: [45, 34],
      color: "#e04f44",
      dashed: true,
      blocked: true,
    },
    // Phase 2: Curved/diagonal arrow showing LB #3 tucking inside!
    {
      id: "invert_arrow",
      startFrame: 265,
      endFrame: 380,
      from: [32, 11],
      to: [46, 25],
      color: "#f2c94c",
      dashed: true,
      arrowHead: true,
    },
    // Phase 3: White CM steps out to press #3 -> opens diagonal split lane to #10!
    {
      id: "press_trap_arrow",
      startFrame: 485,
      endFrame: 615,
      from: [56, 28],
      to: [49, 26],
      color: "#f5f3ec",
      dashed: true,
      arrowHead: true,
    },
    {
      id: "split_lane_preview",
      startFrame: 530,
      endFrame: 645,
      from: [46, 25],
      to: [65, 45],
      color: "#f2c94c",
      dashed: true,
      arrowHead: true,
    },
    // Phase 4: Diagonal through-ball to isolated RW #7 + cutback arrow
    {
      id: "through_ball_arrow",
      startFrame: 680,
      endFrame: 760,
      from: [66, 46],
      to: [88, 56],
      color: "#f2c94c",
      dashed: true,
      arrowHead: true,
    },
    {
      id: "cutback_arrow",
      startFrame: 740,
      endFrame: 800,
      from: [91, 53],
      to: [93, 35],
      color: "#ffffff",
      dashed: true,
      arrowHead: true,
    },
  ],

  // Key player spotlight rings & pills
  highlights: [
    { playerId: "red_6", startFrame: 110, endFrame: 240, color: "#e04f44", label: "TRAPPED #6" },
    { playerId: "red_3", startFrame: 260, endFrame: 450, color: "#f2c94c", label: "INVERTED #3" },
    { playerId: "red_10", startFrame: 520, endFrame: 710, color: "#f2c94c", label: "FREE #10" },
    { playerId: "red_7", startFrame: 700, endFrame: 785, color: "#f2c94c", label: "1v1 ISOLATED" },
  ],

  // Classic Tifo dashed phase badges + silent visual captions
  phases: [
    {
      id: "p1",
      startFrame: 82,
      endFrame: 248,
      badge: "THE 4-4-2 TRAP",
      position: "top-left",
      callout: "2 vs 1 IN MIDFIELD",
      caption:
        "In a classic 4-3-3, White's compact 4-4-2 shadows the lone #6 and seals the center.",
    },
    {
      id: "p2",
      startFrame: 256,
      endFrame: 448,
      badge: "INVERTED SHIFT",
      position: "top-left",
      callout: "4-3-3  →  3-2-5 BOX",
      caption:
        "Left-back #3 steps 10m inside beside #6, turning midfield into a 4 vs 2 box overload.",
    },
    {
      id: "p3",
      startFrame: 455,
      endFrame: 638,
      badge: "VORONOI OVERLOAD",
      position: "top-left",
      callout: "LIVE SPACE CONTROL",
      caption:
        "When White's midfielder steps out to press #3, the Voronoi pocket explodes open for #10.",
    },
    {
      id: "p4",
      startFrame: 646,
      endFrame: 845,
      badge: "PROGRESSION",
      position: "bottom-right",
      callout: "HALF-SPACE SPLIT → GOAL",
      caption:
        "#3 splits the press to #10 → diagonal ball isolates #7 1v1 → cutback finish. Geometry wins.",
    },
  ],

  // 22 Players (11 Red attacking Left->Right, 11 White defending in 4-4-2)
  players: [
    // --- RED TEAM (4-3-3 transforming into 3-2-5) ---
    {
      id: "red_1",
      number: 1,
      team: "gk_red",
      skin: "#d8a47f",
      hair: "#241c15",
      keyframes: [
        { frame: 75, x: 9, y: 34 },
        { frame: 450, x: 14, y: 34 },
        { frame: 850, x: 20, y: 34 },
      ],
    },
    {
      id: "red_4", // LCB -> slides central-left in back-3
      number: 4,
      team: "red",
      skin: "#c68b59",
      hair: "#1e1a18",
      keyframes: [
        { frame: 75, x: 24, y: 24 },
        { frame: 250, x: 26, y: 24 },
        { frame: 330, x: 30, y: 20 },
        { frame: 640, x: 36, y: 20 },
        { frame: 850, x: 46, y: 21 },
      ],
    },
    {
      id: "red_5", // RCB -> slides central in back-3
      number: 5,
      team: "red",
      skin: "#e0b592",
      hair: "#4a3320",
      keyframes: [
        { frame: 75, x: 24, y: 44 },
        { frame: 250, x: 26, y: 43 },
        { frame: 330, x: 31, y: 36 },
        { frame: 640, x: 38, y: 36 },
        { frame: 850, x: 48, y: 36 },
      ],
    },
    {
      id: "red_2", // RB -> tucks into RCB of back-3
      number: 2,
      team: "red",
      skin: "#8d5524",
      hair: "#151515",
      keyframes: [
        { frame: 75, x: 31, y: 58 },
        { frame: 250, x: 32, y: 57 },
        { frame: 330, x: 34, y: 51 },
        { frame: 640, x: 42, y: 51 },
        { frame: 850, x: 52, y: 50 },
      ],
    },
    {
      id: "red_3", // THE STAR: INVERTED LEFT-BACK (#3)
      number: 3,
      team: "red",
      skin: "#e4b996",
      hair: "#6e4e2a",
      keyframes: [
        { frame: 75, x: 31, y: 10 },
        { frame: 245, x: 32, y: 11 },
        { frame: 340, x: 46, y: 25 }, // Inverts inside!
        { frame: 520, x: 47, y: 25 },
        { frame: 640, x: 49, y: 26 }, // Plays the killer split pass!
        { frame: 760, x: 56, y: 27 },
        { frame: 850, x: 60, y: 28 },
      ],
    },
    {
      id: "red_6", // Holding #6 pivot
      number: 6,
      team: "red",
      skin: "#c68b59",
      hair: "#1f1b18",
      keyframes: [
        { frame: 75, x: 44, y: 34 },
        { frame: 245, x: 45, y: 34 },
        { frame: 340, x: 46, y: 41 }, // Shifts slightly right to form double pivot with #3
        { frame: 640, x: 49, y: 41 },
        { frame: 850, x: 58, y: 40 },
      ],
    },
    {
      id: "red_8", // Left Interior #8 (upper-left corner of Box Midfield)
      number: 8,
      team: "red",
      skin: "#d8a47f",
      hair: "#2d2219",
      keyframes: [
        { frame: 75, x: 57, y: 23 },
        { frame: 250, x: 58, y: 23 },
        { frame: 340, x: 61, y: 24 },
        { frame: 640, x: 64, y: 24 },
        { frame: 760, x: 78, y: 24 },
        { frame: 850, x: 84, y: 26 },
      ],
    },
    {
      id: "red_10", // Right Interior #10 (THE FREE MAN in the Voronoi pocket!)
      number: 10,
      team: "red",
      skin: "#9f683c",
      hair: "#171514",
      keyframes: [
        { frame: 75, x: 57, y: 45 },
        { frame: 250, x: 59, y: 45 },
        { frame: 340, x: 62, y: 44 },
        { frame: 540, x: 65, y: 46 }, // Finds the huge pocket!
        { frame: 675, x: 67, y: 46 }, // Receives line-breaking pass!
        { frame: 760, x: 77, y: 44 },
        { frame: 850, x: 82, y: 42 },
      ],
    },
    {
      id: "red_11", // Left Winger holding width high
      number: 11,
      team: "red",
      skin: "#8d5524",
      hair: "#141414",
      keyframes: [
        { frame: 75, x: 69, y: 10 },
        { frame: 340, x: 74, y: 9 },
        { frame: 640, x: 78, y: 10 },
        { frame: 780, x: 89, y: 18 },
        { frame: 850, x: 91, y: 21 },
      ],
    },
    {
      id: "red_9", // Striker pinning both CBs -> attacks 6-yard box for cutback!
      number: 9,
      team: "red",
      skin: "#e0b592",
      hair: "#593e25",
      keyframes: [
        { frame: 75, x: 73, y: 34 },
        { frame: 340, x: 76, y: 34 },
        { frame: 640, x: 80, y: 33 },
        { frame: 740, x: 88, y: 34 },
        { frame: 782, x: 93, y: 35 }, // Meets cutback & finishes!
        { frame: 850, x: 95, y: 35 },
      ],
    },
    {
      id: "red_7", // Right Winger isolated 1v1 -> sprints into box for cutback!
      number: 7,
      team: "red",
      skin: "#c68b59",
      hair: "#1c1816",
      keyframes: [
        { frame: 75, x: 69, y: 58 },
        { frame: 340, x: 74, y: 59 },
        { frame: 640, x: 78, y: 59 },
        { frame: 725, x: 89, y: 56 }, // Receives diagonal through-ball!
        { frame: 760, x: 92, y: 52 }, // Cuts back!
        { frame: 850, x: 93, y: 49 },
      ],
    },

    // --- WHITE TEAM (Compact 4-4-2 mid-block) ---
    {
      id: "white_1",
      number: 1,
      team: "gk_white",
      skin: "#e0b592",
      hair: "#3c2a1a",
      keyframes: [
        { frame: 75, x: 97, y: 34 },
        { frame: 700, x: 98, y: 36 },
        { frame: 795, x: 100, y: 38 }, // Dives slightly late
        { frame: 850, x: 100, y: 38 },
      ],
    },
    {
      id: "white_9", // Right striker shadowing #6
      number: 9,
      team: "white",
      skin: "#d8a47f",
      hair: "#2a2018",
      keyframes: [
        { frame: 75, x: 40, y: 28 },
        { frame: 250, x: 41, y: 29 },
        { frame: 360, x: 41, y: 27 },
        { frame: 640, x: 44, y: 27 },
        { frame: 850, x: 52, y: 28 },
      ],
    },
    {
      id: "white_10", // Left striker shadowing #6
      number: 10,
      team: "white",
      skin: "#c68b59",
      hair: "#1a1715",
      keyframes: [
        { frame: 75, x: 40, y: 40 },
        { frame: 250, x: 41, y: 39 },
        { frame: 360, x: 42, y: 41 },
        { frame: 640, x: 45, y: 41 },
        { frame: 850, x: 54, y: 41 },
      ],
    },
    {
      id: "white_7", // Right Midfielder
      number: 7,
      team: "white",
      skin: "#e4b996",
      hair: "#4d3520",
      keyframes: [
        { frame: 75, x: 56, y: 15 },
        { frame: 350, x: 57, y: 16 },
        { frame: 640, x: 60, y: 17 },
        { frame: 850, x: 72, y: 19 },
      ],
    },
    {
      id: "white_6", // Right CM — gets Baited out to press inverted #3!
      number: 6,
      team: "white",
      skin: "#9f683c",
      hair: "#181615",
      keyframes: [
        { frame: 75, x: 55, y: 28 },
        { frame: 350, x: 56, y: 28 },
        { frame: 475, x: 56, y: 28 },
        { frame: 555, x: 50, y: 26 }, // Steps out to press #3 -> breaks 4-4-2 structure!
        { frame: 660, x: 51, y: 27 },
        { frame: 850, x: 66, y: 30 },
      ],
    },
    {
      id: "white_8", // Left CM — caught in 2v1 between #6 and #10!
      number: 8,
      team: "white",
      skin: "#d8a47f",
      hair: "#241b14",
      keyframes: [
        { frame: 75, x: 55, y: 40 },
        { frame: 350, x: 56, y: 39 },
        { frame: 555, x: 57, y: 36 }, // Slides over to cover gap -> leaves #10 wide open!
        { frame: 675, x: 61, y: 39 },
        { frame: 850, x: 75, y: 39 },
      ],
    },
    {
      id: "white_11", // Left Midfielder
      number: 11,
      team: "white",
      skin: "#8d5524",
      hair: "#121212",
      keyframes: [
        { frame: 75, x: 56, y: 53 },
        { frame: 350, x: 58, y: 54 },
        { frame: 640, x: 62, y: 55 },
        { frame: 850, x: 76, y: 54 },
      ],
    },
    {
      id: "white_2", // RB pinning Red #11
      number: 2,
      team: "white",
      skin: "#e0b592",
      hair: "#362516",
      keyframes: [
        { frame: 75, x: 74, y: 14 },
        { frame: 350, x: 77, y: 13 },
        { frame: 640, x: 80, y: 14 },
        { frame: 850, x: 90, y: 20 },
      ],
    },
    {
      id: "white_4", // RCB
      number: 4,
      team: "white",
      skin: "#c68b59",
      hair: "#1c1816",
      keyframes: [
        { frame: 75, x: 75, y: 28 },
        { frame: 350, x: 78, y: 28 },
        { frame: 640, x: 82, y: 28 },
        { frame: 780, x: 91, y: 30 },
        { frame: 850, x: 93, y: 31 },
      ],
    },
    {
      id: "white_5", // LCB
      number: 5,
      team: "white",
      skin: "#d8a47f",
      hair: "#2a2018",
      keyframes: [
        { frame: 75, x: 75, y: 40 },
        { frame: 350, x: 78, y: 40 },
        { frame: 640, x: 82, y: 41 },
        { frame: 740, x: 89, y: 43 },
        { frame: 850, x: 93, y: 42 },
      ],
    },
    {
      id: "white_3", // LB isolated 1v1 against Red #7
      number: 3,
      team: "white",
      skin: "#8d5524",
      hair: "#141414",
      keyframes: [
        { frame: 75, x: 74, y: 54 },
        { frame: 350, x: 77, y: 55 },
        { frame: 640, x: 81, y: 55 },
        { frame: 730, x: 88, y: 52 }, // Beaten on outside by #7
        { frame: 850, x: 92, y: 49 },
      ],
    },
  ],

  // Crisp passing sequence synced with player runs
  ball: [
    { frame: 75, x: 10.5, y: 34, z: 0 },
    { frame: 100, x: 25, y: 24, z: 0 }, // GK -> LCB #4
    { frame: 165, x: 25.5, y: 24.5, z: 0 },
    { frame: 195, x: 26.5, y: 42.5, z: 0 }, // #4 -> RCB #5 (sideways, blocked center)
    { frame: 250, x: 27, y: 42, z: 0 },
    { frame: 305, x: 30.5, y: 20.5, z: 0 }, // Back to LCB #4 during inverted shift
    { frame: 355, x: 45.5, y: 25, z: 0 }, // #4 -> Inverted #3!
    { frame: 635, x: 48.5, y: 26, z: 0 }, // #3 holds ball, baiting White #6
    { frame: 672, x: 66.5, y: 46, z: 0.4 }, // Line-breaking pass #3 -> Free #10!
    { frame: 690, x: 67.2, y: 46, z: 0 },
    { frame: 726, x: 88.8, y: 55.8, z: 0.9 }, // Diagonal lofted through-ball to #7!
    { frame: 758, x: 91.8, y: 52, z: 0 }, // #7 drives to byline
    { frame: 781, x: 93, y: 35, z: 0 }, // Cutback to #9!
    { frame: 798, x: 106.2, y: 32.5, z: 1.2 }, // GOAL into top corner!
    { frame: 850, x: 106.2, y: 32.5, z: 0 },
  ],
};
