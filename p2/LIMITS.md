# P2 perception limitations

The current detector is an offline classical baseline. It combines HSV color
saliency with a slow-learning MOG2 foreground mask and a contour filter. It is
not a trained fish detector and should not be treated as production-grade.

Known risks to check on real clips:

- Fish whose color is close to the water/background can be missed.
- Strong reflections, glare, bubbles, plants, or decorations can create false
  detections.
- Fish that overlap can be merged into one contour and may receive one ID.
- Very small, distant, or heavily occluded fish may be filtered by area.
- Abrupt camera motion or lighting changes can temporarily disturb MOG2.
- Long occlusions can end a track and cause a new ID after the gap limit.
- The seed cartoons are much cleaner than real aquarium footage; seed scores do
  not represent real-world accuracy.

