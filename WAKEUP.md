# Project wakeup

## Current objective

Complete the large-language-model course final paper and its presentation.

## Confirmed facts

- Author: 程启航
- Institution: 深圳技术大学
- Topic: 面向长程任务的大语言模型智能体 Harness 状态管理与验证闭环
- The initial DOCX is preserved under `inputs/`.
- The source draft contains stale identity text that must be corrected in the derived revision.
- The project remote is the private GitHub repository `Legolas0412/llm-course-final`.
- Engineering-drawing case 01 uses the user-confirmed 2D acceptance standard in `evidence/engineering-drawing-acceptance.md`: show the 45-degree transfer construction, retain exactly four intersection curves with the confirmed line types, and draw no extra hidden lines. Its current interactive 3D model has already passed acceptance and should remain unchanged unless new 3D evidence appears.
- The case-01 "repeat point sampling" explanation must be user-dragged rather than a static figure or autoplay: dragging A directly on the plan-view circle, or dragging the angle slider, must move the 45-degree turn, A-double-prime and A-prime together.
- Final engineering-drawing delivery order is fixed: (1) give the correct 2D answer first, (2) give the draggable 3D model with standard-view buttons, and (3) only when the construction is hard to understand from the answer alone, add a user-dragged point-construction explanation. The third layer is optional and must never become autoplay or replace the answer.
- Engineering-drawing acceptance is topology-first: verify every component against all supplied projections before reviewing line types or page styling. Even when only one view is missing, the delivered answer must show the known views and completed view together in the source-question arrangement. Skill output is only a candidate and must be discarded whenever it conflicts with the source drawing or a user-confirmed reference.
- The downloaded project Skills `.agents/skills/cad` and `.agents/skills/engineering-drawing` were removed at the user's explicit request after repeated topology errors. Do not reinstall or use them for later engineering-drawing questions unless the user explicitly reverses this decision; solve from the source drawing, confirmed references, cross-view projection checks, and direct project code.
- Case 02 tests that contract on a two-view construction exercise. The user-confirmed topology is a rounded base with two vertical mounting holes, a rear arch plate with a transverse bore, and a central triangular gusset. Its answer must display the front, top, and completed left views together in the source-question arrangement; the left view must include the gusset's visible diagonal. A draggable 3D model is required, while point-drag interaction is not needed.
- Case 03 is user-confirmed correct: a vertical regular pentagonal prism with A/B/C surface points. Its layout is immutable—front view upper-left, top view lower-left, side view upper-right. The completed front view has three internal vertical edges, the side view has one, and the plan is a point-up pentagon. This case requires user-dragged linked point projection after the answer and 3D model.

## Next action

Ask for the course brief, grading rubric, deadline, paper format/length, and presentation duration/page limit. Then diagnose and revise the paper before building the PPT.
