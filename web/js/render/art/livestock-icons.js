// Twemoji livestock SVGs are kept as unmodified source files. The visible
// bounds are measured in a 512 by 512 rendering and are used only for scale
// and placement. License details live beside the assets.

const DEFINITIONS = Object.freeze({
  cattle: Object.freeze({ file: "cattle.svg", bounds: [3, 95, 512, 512], height: 0.48 }),
  sheep_goats: Object.freeze({ file: "sheep-goats.svg", bounds: [0, 50, 509, 512], height: 0.48 }),
  horses: Object.freeze({ file: "horse.svg", bounds: [1, 47, 511, 512], height: 0.5 }),
  camels: Object.freeze({ file: "camel.svg", bounds: [16, 42, 510, 512], height: 0.5 }),
});

const canLoadImages = typeof Image !== "undefined";

export const LIVESTOCK_ICON_ART = Object.freeze(Object.fromEntries(
  Object.entries(DEFINITIONS).map(([kind, definition]) => {
    const image = canLoadImages ? new Image() : null;
    if (image) image.src = new URL(`../../../assets/livestock/${definition.file}`, import.meta.url).href;
    return [kind, Object.freeze({ ...definition, image, flipX: true })];
  }),
));

export const LIVESTOCK_ICONS_READY = canLoadImages
  ? Promise.all(Object.values(LIVESTOCK_ICON_ART).map(({ image }) => image.decode().catch(() => null)))
  : Promise.resolve();
