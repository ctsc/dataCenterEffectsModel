import java.awt.Component;
import java.awt.Container;
import java.awt.Dialog;
import java.awt.EventQueue;
import java.awt.Frame;
import java.awt.Window;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;
import javax.swing.AbstractButton;
import org.nlogo.app.App;

// drives the NetLogo 7 GUI thru the Controlling API: open the model, apply
// settings, run a bit, export the interface png and paint every open window
// (incl the System Dynamics Modeler) to png.
// usage: java -cp "<netlogo app>/*;." Snap model.nlogox outdir name "cmd1" "cmd2" ...
public class Snap {
    // grab the window contents into a buffered image and save it
    static void paint(Window w, File f) throws Exception {
        int width = Math.max(1, w.getWidth());
        int height = Math.max(1, w.getHeight());
        BufferedImage img = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        EventQueue.invokeAndWait(() -> w.paint(img.getGraphics()));
        ImageIO.write(img, "png", f);
    }

    static String path(String dir, String file) {
        return new File(dir, file).getAbsolutePath().replace("\\", "/");
    }

    // decline NetLogo 7's first-run "Data Consent" (usage stats) dialog so the
    // run can go unattended, returns true if it found and clicked No
    static boolean clickNo(Container c) {
        for (Component k : c.getComponents()) {
            if (k instanceof AbstractButton) {
                AbstractButton b = (AbstractButton) k;
                if ("No".equals(b.getText())) {
                    b.doClick();
                    return true;
                }
            }
            if (k instanceof Container && clickNo((Container) k)) {
                return true;
            }
        }
        return false;
    }

    public static void main(String[] args) throws Exception {
        String model = args[0];
        String out = args[1];
        String name = args[2];
        // background thread that watches for the data consent dialog and
        // clicks No on it every 300ms so nothing blocks
        Thread watcher = new Thread(() -> {
            while (true) {
                for (Window w : Window.getWindows()) {
                    if (w instanceof Dialog && w.isShowing() && "Data Consent".equals(((Dialog) w).getTitle())) {
                        EventQueue.invokeLater(() -> clickNo(w));
                    }
                }
                try {
                    Thread.sleep(300);
                } catch (InterruptedException e) {
                    return;
                }
            }
        });
        watcher.setDaemon(true);
        watcher.start();
        // boot the netlogo app then open the model
        App.main(new String[0]);
        EventQueue.invokeAndWait(() -> {
            try {
                App.app().open(model, true);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        });
        // setup, apply whatever commands were passed in, setup again, run 20 ticks
        App app = App.app();
        app.command("setup");
        for (int i = 3; i < args.length; i++) {
            app.command(args[i]);
        }
        app.command("setup");
        app.command("while [ticks < 20] [ go ]");
        Thread.sleep(1500);
        String png = path(out, name + ".png");
        app.command("export-interface \"" + png + "\"");
        if (name.endsWith("_1")) {
            // only do this for the first config, paint every frame we can find
            int k = 0;
            for (Frame fr : Frame.getFrames()) {
                if (!fr.isShowing()) {
                    continue;
                }
                if (fr.getTitle().contains("System Dynamics")) {
                    // the modeler window needs a bigger size before painting
                    EventQueue.invokeAndWait(() -> {
                        fr.setSize(1680, 1060);
                        fr.validate();
                    });
                    Thread.sleep(1500);
                    paint(fr, new File(out, name + "_sd_modeler.png"));
                } else {
                    paint(fr, new File(out, name + "_window" + (k++) + ".png"));
                }
            }
            // also grab the power plot as csv for the report
            String csv = path(out, name + "_load.csv");
            app.command("export-plot \"Power: MW signed, on the grid, and running\" \"" + csv + "\"");
        }
        System.out.println("SNAP_DONE " + png);
        System.exit(0);
    }
}
