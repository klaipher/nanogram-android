package org.telegram.messenger.nanogram;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * javac compiles against the androidx versions the project names, the app runs with the ones its libraries pull in. A method of ours
 * that a newer superclass declares final then stops the class from loading: LaunchActivity did, and the app died at launch.
 */
public class AndroidXOverrideTest {
    @Test
    public void everyClassLoadsAgainstTheRuntimeLibraries() throws Exception {
        File location = new File(org.telegram.messenger.BuildVars.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        ClassLoader loader = getClass().getClassLoader();
        List<String> names;
        if (location.isDirectory()) {
            Path root = location.toPath();
            try (Stream<Path> files = Files.walk(root)) {
                names = files.map(p -> root.relativize(p).toString()).collect(Collectors.toList());
            }
        } else {
            try (java.util.zip.ZipFile zip = new java.util.zip.ZipFile(location)) {
                names = zip.stream().map(java.util.zip.ZipEntry::getName).collect(Collectors.toList());
            }
        }
        List<String> failures = new ArrayList<>();
        int loaded = 0;
        for (String name : names) {
            if (!name.endsWith(".class") || !name.startsWith("org/telegram/")) {
                continue;
            }
            try {
                Class.forName(name.substring(0, name.length() - 6).replace('/', '.'), false, loader);
                loaded++;
            } catch (NoClassDefFoundError | ClassNotFoundException ignored) {
                // ignored: optional platform or vendor classes are not on the test classpath.
            } catch (LinkageError e) {
                failures.add(e.toString());
            }
        }
        assertTrue("classes found: " + loaded, loaded > 1000);
        assertTrue(String.join("\n", failures), failures.isEmpty());
    }
}
