<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use function CrimsonCore\scanThemePlugins;

require_once __DIR__ . '/../src/lib/Conflicts.php';

// Exercise the same installed-plugin scan as the WebGUI with one unfamiliar
// plugin and one known theme. The latter must always win over its README.
$themes = [
    'A dark theme for the Unraid WebGUI.',
    'A modern theme for Unraid.',
    "#### Future\n\nA dark, neon WebGUI theme for Unraid.",
    'Example is a fully customizable Unraid theme with six palettes.',
    '<strong>Example</strong>: A theme plugin for the Unraid web interface.',
    'An Unraid Web UI theme by Example.',
    'A global theme for Unraid’s WebGUI.',
    "#### Future\r\nA WebGUI theme for Unraid 7.2+\r\n\r\nFeatures",
];
$others = [
    'A widget matching the Unraid theme.',
    'A widget supporting the Unraid theme.',
    'A widget supporting Unraid theme changes.',
    'Unraid theme compatibility',
    'Unraid theme support for the status widget.',
    'A WebGUI theme switcher.',
    'A monitor for the Unraid WebGUI theme.',
    'A theme for the Unraid login page only.',
    "A dark theme for Unraid's login page.",
    'A theme for the Unraid WebGUI login screen.',
    'A login-only Unraid theme.',
    'A WebGUI theme for the Unraid Apps page.',
    'A theme for Unraid Connect.',
    'A theme for Unraid 7 login pages.',
    'A theme for Unraid 7.2 login pages.',
    'A widget. Works with any Unraid theme.',
    str_repeat('x', 512) . "\nA theme for Unraid.",
];

$dir = sys_get_temp_dir() . '/cc-conflicts-' . bin2hex(random_bytes(8));
mkdir($dir, 0700);
try {
    foreach (['Aurora-Theme', 'sample'] as $name) {
        mkdir("$dir/$name");
        symlink("$dir/$name/README.md", "$dir/$name.plg");
    }
    file_put_contents("$dir/Aurora-Theme/README.md", 'A widget matching the Unraid theme.');
    foreach (['aether-glass'=>'Aether Glass', 'unraid-themer'=>'Unraid Themer',
              'cyberpunk-theme'=>'Cyberpunk Theme', 'theme.studio'=>'Theme Studio'] as $id=>$title) {
        symlink("$dir/Aurora-Theme/README.md", "$dir/$id.plg");
        try {
            if (!in_array($title, scanThemePlugins($dir, $dir), true)) throw new \RuntimeException($id);
        } finally {
            unlink("$dir/$id.plg");
        }
    }
    foreach (array_merge($themes, $others) as $text) {
        file_put_contents("$dir/sample/README.md", $text);
        $expected = in_array($text, $themes, true) ? ['Aurora Theme', 'sample'] : ['Aurora Theme'];
        if (scanThemePlugins($dir, $dir) !== $expected) {
            throw new \RuntimeException("Unexpected theme detection for $text");
        }
    }
    echo "Theme description checks passed.\n";
} finally {
    foreach (['Aurora-Theme', 'sample'] as $name) {
        unlink("$dir/$name.plg");
        unlink("$dir/$name/README.md");
        rmdir("$dir/$name");
    }
    rmdir($dir);
}
