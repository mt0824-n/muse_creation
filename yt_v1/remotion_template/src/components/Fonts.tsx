import { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

let fontsPromise: Promise<void> | null = null;

export const loadLocalFonts = (): Promise<void> => {
  if (fontsPromise) return fontsPromise;
  fontsPromise = (async () => {
    const specs = [
      { family: "MontserratBlack", path: "fonts/Montserrat-Black.otf", weight: "900" },
      { family: "BebasNeueBold", path: "fonts/BebasNeue-Bold.otf", weight: "700" },
    ];
    await Promise.all(
      specs.map(async (s) => {
        const face = new FontFace(s.family, `url("${staticFile(s.path)}")`, {
          weight: s.weight,
          style: "normal",
        });
        await face.load();
        document.fonts.add(face);
      }),
    );
  })();
  return fontsPromise;
};

export const FontLoader: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("Loading local Montserrat/Bebas fonts"));

  useEffect(() => {
    loadLocalFonts()
      .then(() => {
        setReady(true);
        continueRender(handle);
      })
      .catch((err) => {
        cancelRender(err);
      });
  }, [handle]);

  if (!ready) return null;
  return <>{children}</>;
};
