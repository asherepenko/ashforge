// Extract dependency source JARs into build/extractedSources/<artifact-name>/
// Usage: ./gradlew extractSources
// Then search: build/extractedSources/<library>/**/*.{java,kt}
tasks.register("extractSources") {
    val sourcesDir = layout.buildDirectory.dir("extractedSources")
    doLast {
        configurations["debugCompileClasspath"]
            .allDependencies
            .filterNot { it is ProjectDependency }
            .filter { it.group != null && it.version != null }
            .forEach { dependency ->
                val notation = "${dependency.group}:${dependency.name}:${dependency.version}:sources"
                try {
                    val sourcesConfiguration = configurations.detachedConfiguration(dependencies.create(notation))
                    sourcesConfiguration.isTransitive = false
                    val files = sourcesConfiguration.resolve()
                    files.forEach { file ->
                        copy {
                            from(zipTree(file))
                            into(sourcesDir.get().dir(dependency.name))
                        }
                    }
                } catch (_: Throwable) { /* no sources published */ }
            }
    }
}
