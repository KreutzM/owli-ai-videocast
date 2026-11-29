# Creation of Way-Buddy · English v3 storyboard

**Approved for the moving preview.** The approved English transcript sets the cuts. Podcast time starts with the original audio. Film time includes the five-second title card and rounds each cut up to the next frame at 30 fps.

The planned runtime is 17:23.233. The final illustration holds during the two-second pause from 16:43.233. The approved English Charon narration starts at 16:45.233.

| Podcast time | Film time | On-screen heading | Motif |
| --- | --- | --- | --- |
| — | 00:00.000 | Creation of Way-Buddy | Light title card with IncluLearn.ai and THM. |
| 00:00.000 | 00:05.000 | Learning to see the sidewalk | AI illustration · The existing fictional construction scene introduces the pedestrian perspective. |
| 00:10.461 | 00:15.467 | From a street scene to a mobile aid | Vector diagram · Three icons connect scenes, masks and the phone. |
| 00:30.541 | 00:35.567 | Orientation with a guide dog | AI illustration · Guide dog and handler on a sidewalk. |
| 00:36.085 | 00:41.100 | A sidewalk can change | AI illustration · Illustration with foreground bicycle and low branch. |
| 00:42.728 | 00:47.733 | What can a camera add? | Vector diagram · Camera image and processing schematic. |
| 00:54.211 | 00:59.233 | What a sidewalk aid needs to see | Vector diagram · Stylised sidewalk route viewed from above. |
| 01:03.824 | 01:08.833 | A different point of view | AI illustration · Two views of the same corner place the user at different heights. |
| 01:18.820 | 01:23.833 | Details a pedestrian needs | Vector diagram · Close-up of a small object in the street scene. |
| 01:37.925 | 01:42.933 | Why new training images are needed | Vector diagram · Diagram connects where the system is used, how it sees and what it learns. |
| 01:47.931 | 01:52.933 | Labeling a scene pixel by pixel | Vector diagram · Road scene and corresponding mask side by side. |
| 01:59.117 | 02:04.133 | Drawing every label by hand | Vector diagram · Steps in manual annotation. |
| 02:21.462 | 02:26.467 | One sidewalk, different conditions | Vector diagram · Same street in daylight and rain. |
| 02:34.371 | 02:39.400 | Two pretrained models share the work | Vector diagram · Pretraining, a foundation model and a new task. |
| 02:41.312 | 02:46.333 | From a text prompt to a mask | Vector diagram · Matched views show the search rectangle then the sidewalk mask. |
| 02:57.688 | 03:02.700 | Stage one · Locate the sidewalk | Vector diagram · A bounded region on the full sidewalk image. |
| 03:11.448 | 03:16.467 | Why small objects matter | Vector diagram · Zoomed schematic of a small sidewalk feature. |
| 03:21.075 | 03:26.100 | Find the object in context | Vector diagram · Full scene with the detected area in context. |
| 03:45.056 | 03:50.067 | A crop can hide the context | Vector diagram · Isolated crop illustrates ambiguity in a small region. |
| 03:56.660 | 04:01.667 | The context comes first | Vector diagram · The same crop is set in its street surroundings. |
| 04:00.132 | 04:05.133 | Pass the box to SAM | Vector diagram · The same sidewalk example links localization and masking. |
| 04:09.652 | 04:14.667 | Stage two · Trace the region | Vector diagram · Hatching isolates sidewalk pixels. |
| 04:21.418 | 04:26.433 | How well do the labels match? | Vector diagram · Published sidewalk IoU and size of the manual reference subset. |
| 04:38.036 | 04:43.067 | A person reviews each image | Vector diagram · A proposed mask passes through human inspection. |
| 04:42.458 | 04:47.467 | The review filters whole images | Vector diagram · An accurately proportioned 215/78 split of the original 293 images. |
| 05:07.018 | 05:12.033 | Automatic proposals, human review | Vector diagram · Reviewed image and mask pairs feed the training set. |
| 05:22.486 | 05:27.500 | A mask can cross the curb | Vector diagram · Two schematics compare a spillover with the reference edge. |
| 05:42.731 | 05:47.733 | From BGH to BGH-A | Vector diagram · The count and percentage panel returns as the hosts discuss dataset size. |
| 06:08.408 | 06:13.433 | Ways to add variety | Vector diagram · Matching views demonstrate changing the source image brightness. |
| 06:28.319 | 06:33.333 | Generating a new training scene | Vector diagram · A schematic shows a scene, variations and training. |
| 06:39.230 | 06:44.233 | Control the layout, vary the scene | Vector diagram · A mask supplies layout while text supplies lighting or weather. |
| 07:00.032 | 07:05.033 | Change the light or weather | Vector diagram · The same route appears in two illustrative conditions. |
| 07:15.986 | 07:21.000 | The task changes the result | Vector diagram · Two comparable schematic views show the category choices. |
| 07:31.831 | 07:36.833 | Augmenting the original images | Vector diagram · Matching scenes clarify what changes while the source content stays recognizable. |
| 07:44.599 | 07:49.600 | Fast-SCNN with augmentation | Vector diagram · Two exact mIoU values for the same model and task. |
| 07:53.087 | 07:58.100 | More variants can cost more training time | Vector diagram · A schematic pairs mask quality with computation. |
| 08:18.767 | 08:23.800 | Training scenes shape the model | Vector diagram · Street context places data variation in its real setting. |
| 08:34.817 | 08:39.833 | More classes make a harder task | Vector diagram · A sidewalk scene distinguishes the obstacle and ground. |
| 08:50.204 | 08:55.233 | U-Net · Workshop augmentation result | Vector diagram · Published U-Net values and explicit experiment labels. |
| 09:07.269 | 09:12.300 | Choose examples for the task | Vector diagram · Same three-step schematic anchors the recommendation to data. |
| 09:32.359 | 09:37.367 | Comparing four segmentation models | Vector diagram · Four model names used in the workshop. |
| 09:44.244 | 09:49.267 | How much do the masks overlap? | Vector diagram · Reference and prediction jointly show the union. |
| 09:50.686 | 09:55.700 | Safe travel needs its own evaluation | Vector diagram · A mask comparison is shown separately from pathfinding and field tests. |
| 10:09.576 | 10:14.600 | Two scores above 80% | Vector diagram · DeepLabV3+ and U-Net mIoU side by side. |
| 10:23.846 | 10:28.867 | Two training datasets | Vector diagram · Two label sets shown in matching image stacks. |
| 10:34.472 | 10:39.500 | Comparing the datasets | Vector diagram · Both reported averages with metric and dataset names. |
| 10:48.858 | 10:53.867 | Mask quality and speed | Vector diagram · Visual comparison of segmentation quality and runtime. |
| 10:58.463 | 11:03.467 | DeepLabV3+ on road and sidewalk | Vector diagram · One exact result with explicit classes and condition. |
| 11:11.695 | 11:16.700 | Fast-SCNN inference benchmark | Vector diagram · Large 232.5 fps value with an attribution to the podcast. |
| 11:19.301 | 11:24.333 | Speed and curb boundaries | Vector diagram · Spillover and reference panels visualize the reported limitation. |
| 11:36.293 | 11:41.300 | Models considered for the phone | Vector diagram · Schematic model-to-device transfer. |
| 11:44.782 | 11:49.800 | BiSeNetV2 with augmentation | Vector diagram · Exact comparison with and without offline augmentation. |
| 11:59.409 | 12:04.433 | The WayBuddy smartphone prototype | AI illustration · Existing fictional chest-mounted phone scene. |
| 12:09.109 | 12:14.133 | Inference on a Samsung A52s | Vector diagram · Phone centered on an on-device processing schematic. |
| 12:20.972 | 12:26.000 | Half a second for the full chain | Vector diagram · Separate stages indicate that processing is only part of the delay. |
| 12:31.933 | 12:36.933 | DeepLabV3+ on the test phone | Vector diagram · 420 ms and about 2.4 fps, one card. |
| 12:51.427 | 12:56.433 | Inference times on the test phone | Vector diagram · 420 ms and 230 ms on paired cards, with the model names and fps approximations. |
| 13:08.155 | 13:13.167 | Processing on the phone | Vector diagram · Local flow from images and masks to an on-device result. |
| 13:26.073 | 13:31.100 | A prototype to evaluate | AI illustration · Fictional picture of a prototype test being planned. |
| 13:38.953 | 13:43.967 | When a cue points toward the road | Vector diagram · The route diagram shows a cue diverging into the roadway. |
| 14:06.737 | 14:11.767 | A route needs scene context | Vector diagram · The overhead route represents a decision across a scene. |
| 14:35.603 | 14:40.633 | From a mask to a navigation decision | Vector diagram · Mask quality, planning, and real-world evaluation are shown as distinct steps. |
| 14:51.140 | 14:56.167 | Could depth sensing help? | Vector diagram · Paired paths distinguish the current camera from a possible depth sensor. |
| 15:26.521 | 15:31.533 | What the annotation method shows | Vector diagram · Matching views recap the box and the mask. |
| 15:36.653 | 15:41.667 | Model scores describe mask quality | Vector diagram · Mask overlap and safety testing are shown separately as the hosts return to the benchmark. |
| 16:01.963 | 16:06.967 | How should safe guidance be tested? | Vector diagram · A route diverging toward the road illustrates the closing research question. |
| 16:30.640 | 16:35.667 | Creation of Way-Buddy | AI illustration · Existing fictional planning scene leads into the branding card. |
| — | 16:43.233 | Two seconds of silence | Hold the final illustration. |
| — | 16:45.233 | Funding acknowledgement | Approved English funding card and Google Charon narration. |

The local visual review is `data/image-review/waybuddy-en-v3/WayBuddy-EN-Storyboard-Review.html`. The [image record](bildprotokoll.md) gives the source and treatment of the reused and new assets. The [moving preview](vorschau.md) shows representative passages on the film timeline.
