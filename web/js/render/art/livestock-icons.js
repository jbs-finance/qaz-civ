// Original livestock art shares a 512 by 512 canvas and a common baseline.
// Sheep and goats are one published data group, so its two visual variants
// are selected by the same stable sprite variant used for the other animals.

const DEFINITIONS = Object.freeze({
  cattle: Object.freeze({ files: Object.freeze(["cattle.svg"]), bounds: [45, 75, 505, 445], height: 0.35 }),
  sheep_goats: Object.freeze({ files: Object.freeze(["sheep.svg", "goat.svg"]), bounds: [45, 65, 505, 445], height: 0.35 }),
  horses: Object.freeze({ files: Object.freeze(["horse.svg"]), bounds: [40, 55, 500, 445], height: 0.36 }),
  camels: Object.freeze({ files: Object.freeze(["camel.svg"]), bounds: [50, 15, 505, 445], height: 0.37 }),
});

const canLoadImages = typeof Image !== "undefined";

export const LIVESTOCK_ICON_ART = Object.freeze(Object.fromEntries(
  Object.entries(DEFINITIONS).map(([kind, definition]) => {
    const images = definition.files.map((file) => {
      const image = canLoadImages ? new Image() : null;
      if (image) image.src = new URL(`assets/livestock/${file}`, document.baseURI).href;
      return image;
    });
    return [kind, Object.freeze({ ...definition, images: Object.freeze(images) })];
  }),
));

export const LIVESTOCK_ICONS_READY = canLoadImages
  ? Promise.all(Object.values(LIVESTOCK_ICON_ART).flatMap(({ images }) => images.map((image) => image.decode().catch(() => null))))
  : Promise.resolve();
