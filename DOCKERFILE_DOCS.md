# Writing a Dockerfile




## Explanation

A Dockerfile is a text-based document that's used to create a container image. It provides instructions to the image builder on the commands to run, files to copy, startup command, and more.

As an example, the following Dockerfile would produce a ready-to-run Python application:

```dockerfile
FROM python:3.13
WORKDIR /usr/local/app

# Install the application dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy in the source code
COPY src ./src
EXPOSE 8080

# Setup an app user so the container doesn't run as the root user
RUN useradd app
USER app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

### Common instructions

Some of the most common instructions in a `Dockerfile` include:

- `FROM <image>` - this specifies the base image that the build will extend.
- `WORKDIR <path>` - this instruction specifies the "working directory" or the path in the image where files will be copied and commands will be executed.
- `COPY <host-path> <image-path>` - this instruction tells the builder to copy files from the host and put them into the container image.
- `RUN <command>` - this instruction tells the builder to run the specified command.
- `ENV <name> <value>` - this instruction sets an environment variable that a running container will use.
- `EXPOSE <port-number>` - this instruction sets configuration on the image that indicates a port the image would like to expose.
- `USER <user-or-uid>` - this instruction sets the default user for all subsequent instructions.
- `CMD ["<command>", "<arg1>"]` - this instruction sets the default command a container using this image will run.


To read through all of the instructions or go into greater detail, check out the [Dockerfile reference](https://docs.docker.com/engine/reference/builder/).

## Try it out

Just as you saw with the previous example, a Dockerfile typically follows these steps:

1. Determine your base image
2. Install application dependencies
3. Copy in any relevant source code and/or binaries
4. Configure the final image

In this quick hands-on guide, you'll write a Dockerfile that builds a simple Node.js application. If you're not familiar with JavaScript-based applications, don't worry. It isn't necessary for following along with this guide.

### Set up

[Download this ZIP file](https://github.com/docker/getting-started-todo-app/archive/refs/heads/build-image-from-scratch.zip) and extract the contents into a directory on your machine.

If you'd rather not download a ZIP file, clone the https://github.com/docker/getting-started-todo-app project and checkout the `build-image-from-scratch` branch.

### Creating the Dockerfile

Now that you have the project, you’re ready to create the `Dockerfile`.

1. [Download and install](https://www.docker.com/products/docker-desktop/) Docker Desktop.

2. Examine the project.

   Explore the contents of `getting-started-todo-app/app/`. You'll notice that a
   `Dockerfile` already exists. It is a simple text file that you can open in
   any text or code editor.

3. Delete the existing `Dockerfile`.

   For this exercise, you'll pretend you're starting from scratch and will
   create a new `Dockerfile`.

4. Create a file named `Dockerfile` in the `getting-started-todo-app/app/` folder.

    > **Dockerfile file extensions**
    >
    > It's important to note that the `Dockerfile` has _no_ file extension. Some editors
    > will automatically add an extension to the file (or complain it doesn't have one).

5. In the `Dockerfile`, define your base image by adding the following line:

    ```dockerfile
    FROM node:22-alpine
    ```

6. Now, define the working directory by using the `WORKDIR` instruction. This will specify where future commands will run and the directory files will be copied inside the container image.

    ```dockerfile
    WORKDIR /app
    ```

7. Copy all of the files from your project on your machine into the container image by using the `COPY` instruction:

    ```dockerfile
    COPY . .
    ```

8. Install the app's dependencies by using the `yarn` CLI and package manager. To do so, run a command using the `RUN` instruction:

    ```dockerfile
    RUN yarn install --production
    ```

9. Finally, specify the default command to run by using the `CMD` instruction:

    ```dockerfile
    CMD ["node", "./src/index.js"]
    ```
    And with that, you should have the following Dockerfile:


    ```dockerfile
    FROM node:22-alpine
    WORKDIR /app
    COPY . .
    RUN yarn install --production
    CMD ["node", "./src/index.js"]
    ```

> **This Dockerfile isn't production-ready yet**
>
> It's important to note that this Dockerfile is _not_ following all
> of the best practices yet (by design). It will build the app, but the
> builds won't be as fast, or the images as secure, as they could be.
>
> Keep reading to learn more about how to make the image maximize the
> build cache, run as a non-root user, and multi-stage builds.


## Additional resources

To learn more about writing a Dockerfile, visit the following resources:

* [Dockerfile reference](/reference/dockerfile/)
* [Dockerfile best practices](/develop/develop-images/dockerfile_best-practices/)
* [Base images](/build/building/base-images/)
* [Gordon](/ai/gordon/) — Docker's AI assistant can generate a Dockerfile for your project. Ask Gordon to analyze your code and suggest a Dockerfile optimized for your language and framework.

## Next steps

Now that you have created a Dockerfile and learned the basics, it's time to learn about building, tagging, and pushing the images.

[Build, tag and publish the Image](/get-started/docker-concepts/building-images/writing-a-dockerfile/build-tag-and-publish-an-image)


Using uv in Docker
Getting started
Tip

Check out the uv-docker-example project for an example of best practices when using uv to build an application in Docker.

uv provides both distroless Docker images, which are useful for copying uv binaries into your own image builds, and images derived from popular base images, which are useful for using uv in a container. The distroless images do not contain anything but the uv binaries. In contrast, the derived images include an operating system with uv pre-installed.

As an example, to run uv in a container using a Debian-based image:


docker run --rm -it ghcr.io/astral-sh/uv:debian uv --help
Available images
The following distroless images are available:

ghcr.io/astral-sh/uv:latest
ghcr.io/astral-sh/uv:{major}.{minor}.{patch}, e.g., ghcr.io/astral-sh/uv:0.11.29
ghcr.io/astral-sh/uv:{major}.{minor}, e.g., ghcr.io/astral-sh/uv:0.8 (the latest patch version)
And the following derived images are available:

Based on alpine:3.23:
ghcr.io/astral-sh/uv:alpine
ghcr.io/astral-sh/uv:alpine3.23
Based on alpine:3.22:
ghcr.io/astral-sh/uv:alpine3.22
Based on debian:trixie-slim:
ghcr.io/astral-sh/uv:debian-slim
ghcr.io/astral-sh/uv:trixie-slim
Based on buildpack-deps:trixie:
ghcr.io/astral-sh/uv:debian
ghcr.io/astral-sh/uv:trixie
Based on dhi.io/alpine-base:3.23:
ghcr.io/astral-sh/uv:alpine-dhi
ghcr.io/astral-sh/uv:alpine3.23-dhi
Based on dhi.io/debian-base:trixie-debian13:
ghcr.io/astral-sh/uv:debian-dhi
ghcr.io/astral-sh/uv:trixie-dhi
Based on dhi/python:3.x:
ghcr.io/astral-sh/uv:python3.14-dhi
ghcr.io/astral-sh/uv:python3.13-dhi
ghcr.io/astral-sh/uv:python3.12-dhi
ghcr.io/astral-sh/uv:python3.11-dhi
ghcr.io/astral-sh/uv:python3.10-dhi
Based on python3.x-alpine:
ghcr.io/astral-sh/uv:python3.14-alpine
ghcr.io/astral-sh/uv:python3.14-alpine3.23
ghcr.io/astral-sh/uv:python3.13-alpine
ghcr.io/astral-sh/uv:python3.13-alpine3.23
ghcr.io/astral-sh/uv:python3.12-alpine
ghcr.io/astral-sh/uv:python3.12-alpine3.23
ghcr.io/astral-sh/uv:python3.11-alpine
ghcr.io/astral-sh/uv:python3.11-alpine3.23
ghcr.io/astral-sh/uv:python3.10-alpine
ghcr.io/astral-sh/uv:python3.10-alpine3.23
ghcr.io/astral-sh/uv:python3.9-alpine
ghcr.io/astral-sh/uv:python3.9-alpine3.22
Based on python3.x-trixie:
ghcr.io/astral-sh/uv:python3.14-trixie
ghcr.io/astral-sh/uv:python3.13-trixie
ghcr.io/astral-sh/uv:python3.12-trixie
ghcr.io/astral-sh/uv:python3.11-trixie
ghcr.io/astral-sh/uv:python3.10-trixie
ghcr.io/astral-sh/uv:python3.9-trixie
Based on python3.x-slim-trixie:
ghcr.io/astral-sh/uv:python3.14-trixie-slim
ghcr.io/astral-sh/uv:python3.13-trixie-slim
ghcr.io/astral-sh/uv:python3.12-trixie-slim
ghcr.io/astral-sh/uv:python3.11-trixie-slim
ghcr.io/astral-sh/uv:python3.10-trixie-slim
ghcr.io/astral-sh/uv:python3.9-trixie-slim
As with the distroless image, each derived image is published with uv version tags as ghcr.io/astral-sh/uv:{major}.{minor}.{patch}-{base} and ghcr.io/astral-sh/uv:{major}.{minor}-{base}, e.g., ghcr.io/astral-sh/uv:0.11.29-alpine.

In addition, starting with 0.8 each derived image also sets UV_TOOL_BIN_DIR to /usr/local/bin to allow uv tool install to work as expected with the default user.

For more details, see the GitHub Container page.

Installing uv
Use one of the above images with uv pre-installed or install uv by copying the binary from the official distroless Docker image:

Dockerfile

FROM python:3.12-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
Or, with the installer:

Dockerfile

FROM python:3.12-slim-trixie

# The installer requires curl (and certificates) to download the release archive
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates

# Download the latest installer
ADD https://astral.sh/uv/install.sh /uv-installer.sh

# Run the installer then remove it
RUN sh /uv-installer.sh && rm /uv-installer.sh

# Ensure the installed binary is on the `PATH`
ENV PATH="/root/.local/bin/:$PATH"
Note this requires curl to be available.

In either case, it is best practice to pin to a specific uv version, e.g., with:


COPY --from=ghcr.io/astral-sh/uv:0.11.29 /uv /uvx /bin/
Tip

While the Dockerfile example above pins to a specific tag, it's also possible to pin a specific SHA256. Pinning a specific SHA256 is considered best practice in environments that require reproducible builds as tags can be moved across different commit SHAs.


# e.g., using a hash from a previous release
COPY --from=ghcr.io/astral-sh/uv@sha256:2381d6aa60c326b71fd40023f921a0a3b8f91b14d5db6b90402e65a635053709 /uv /uvx /bin/
Or, with the installer:


ADD https://astral.sh/uv/0.11.29/install.sh /uv-installer.sh
Installing a project
If you're using uv to manage your project, you can copy it into the image and install it:

Dockerfile

# Copy the project into the image
COPY . /app

# Disable development dependencies
ENV UV_NO_DEV=1

# Sync the project into a new environment, asserting the lockfile is up to date
WORKDIR /app
RUN uv sync --locked
Important

It is best practice to add .venv to a .dockerignore file in your repository to prevent it from being included in image builds. The project virtual environment is dependent on your local platform and should be created from scratch in the image.

Then, to start your application by default:

Dockerfile

# Presuming there is a `my_app` command provided by the project
CMD ["uv", "run", "my_app"]
Tip

It is best practice to use intermediate layers separating installation of dependencies and the project itself to improve Docker image build times.

See a complete example in the uv-docker-example project.

Using the environment
Once the project is installed, you can either activate the project virtual environment by placing its binary directory at the front of the path:

Dockerfile

ENV PATH="/app/.venv/bin:$PATH"
Or, you can use uv run for any commands that require the environment:

Dockerfile

RUN uv run some_script.py
Tip

Alternatively, the UV_PROJECT_ENVIRONMENT setting can be set before syncing to install to the system Python environment and skip environment activation entirely.

Using installed tools
To use installed tools, ensure the tool bin directory is on the path:

Dockerfile

ENV PATH=/root/.local/bin:$PATH
RUN uv tool install cowsay

docker run -it $(docker build -q .) /bin/bash -c "cowsay -t hello"










Note

The tool bin directory's location can be determined by running the uv tool dir --bin command in the container.

Alternatively, it can be set to a constant location:

Dockerfile

ENV UV_TOOL_BIN_DIR=/opt/uv-bin/
Developing in a container
When developing, it's useful to mount the project directory into a container. With this setup, changes to the project can be immediately reflected in a containerized service without rebuilding the image. However, it is important not to include the project virtual environment (.venv) in the mount, because the virtual environment is platform specific and the one built for the image should be kept.

Mounting the project with docker run
Bind mount the project (in the working directory) to /app while retaining the .venv directory with an anonymous volume:


docker run --rm --volume .:/app --volume /app/.venv [...]
Tip

The --rm flag is included to ensure the container and anonymous volume are cleaned up when the container exits.

See a complete example in the uv-docker-example project.

Configuring watch with docker compose
When using Docker compose, more sophisticated tooling is available for container development. The watch option allows for greater granularity than is practical with a bind mount and supports triggering updates to the containerized service when files change.

Note

This feature requires Compose 2.22.0 which is bundled with Docker Desktop 4.24.

Configure watch in your Docker compose file to mount the project directory without syncing the project virtual environment and to rebuild the image when the configuration changes:

compose.yaml

services:
  example:
    build: .

    # ...

    develop:
      # Create a `watch` configuration to update the app
      #
      watch:
        # Sync the working directory with the `/app` directory in the container
        - action: sync
          path: .
          target: /app
          # Exclude the project virtual environment
          ignore:
            - .venv/

        # Rebuild the image on changes to the `pyproject.toml`
        - action: rebuild
          path: ./pyproject.toml
Then, run docker compose watch to run the container with the development setup.

See a complete example in the uv-docker-example project.

Optimizations
Compiling bytecode
Compiling Python source files to bytecode is typically desirable for production images as it tends to improve startup time (at the cost of increased installation time and image size).

To enable bytecode compilation, use the --compile-bytecode flag:

Dockerfile

RUN uv python install --compile-bytecode
RUN uv sync --compile-bytecode
Alternatively, you can set the UV_COMPILE_BYTECODE environment variable to ensure that all commands within the Dockerfile compile bytecode:

Dockerfile

ENV UV_COMPILE_BYTECODE=1
Note

uv will only compile the standard library of managed Python versions during uv python install. The distributor of unmanaged Python versions decides if the standard library is pre-compiled. For example, the official python image will not have a compiled standard library.

Caching
A cache mount can be used to improve performance across builds:

Dockerfile

ENV UV_LINK_MODE=copy

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync
Changing the UV_LINK_MODE silences warnings about not being able to link files since the cache and sync target are on separate file systems.

If you're not mounting the cache, image size can be reduced by using the --no-cache flag or setting UV_NO_CACHE.

By default, managed Python installations are not cached before being installed. Setting UV_PYTHON_CACHE_DIR can be used in combination with a cache mount:

Dockerfile

ENV UV_PYTHON_CACHE_DIR=/root/.cache/uv/python

RUN --mount=type=cache,target=/root/.cache/uv \
    uv python install
Note

The cache directory's location can be determined by running the uv cache dir command in the container.

Alternatively, the cache can be set to a constant location:

Dockerfile

ENV UV_CACHE_DIR=/opt/uv-cache/
Intermediate layers
If you're using uv to manage your project, you can improve build times by moving your transitive dependency installation into its own layer via the --no-install options.

uv sync --no-install-project will install the dependencies of the project but not the project itself. Since the project changes frequently, but its dependencies are generally static, this can be a big time saver.

Dockerfile

# Install uv
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Change the working directory to the `app` directory
WORKDIR /app

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

# Copy the project into the image
COPY . /app

# Sync the project
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked
Note that the pyproject.toml is required to identify the project root and name, but the project contents are not copied into the image until the final uv sync command.

Tip

If you want to remove additional, specific packages from the sync, use --no-install-package <name>.

Intermediate layers in workspaces
If you're using a workspace, then a couple changes are needed:

Use --frozen instead of --locked during the initially sync.
Use the --no-install-workspace flag which excludes the project and any workspace members.
Dockerfile

# Install uv
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-workspace

COPY . /app

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked
uv cannot assert that the uv.lock file is up-to-date without each of the workspace member pyproject.toml files, so we use --frozen instead of --locked to skip the check during the initial sync. The next sync, after all the workspace members have been copied, can still use --locked and will validate that the lockfile is correct for all workspace members.

Non-editable installs
By default, uv installs projects and workspace members in editable mode, such that changes to the source code are immediately reflected in the environment.

uv sync and uv run both accept a --no-editable flag, which instructs uv to install the project in non-editable mode, removing any dependency on the source code.

In the context of a multi-stage Docker image, --no-editable can be used to include the project in the synced virtual environment from one stage, then copy the virtual environment alone (and not the source code) into the final image.

For example:

Dockerfile

# Install uv
FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Use the system Python across both stages
ENV UV_PYTHON_DOWNLOADS=0

# Change the working directory to the `app` directory
WORKDIR /app

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-editable

# Copy the project into the intermediate image
COPY . /app

# Sync the project
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

FROM python:3.12-slim

# Copy the environment, but not the source code
COPY --from=builder /app/.venv /app/.venv

# Run the application
CMD ["/app/.venv/bin/hello"]
Using uv temporarily
If uv isn't needed in the final image, the binary can be mounted in each invocation:

Dockerfile

RUN --mount=from=ghcr.io/astral-sh/uv,source=/uv,target=/bin/uv \
    uv sync
Using the pip interface
Installing a package
The system Python environment is safe to use this context, since a container is already isolated. The --system flag can be used to install in the system environment:

Dockerfile

RUN uv pip install --system ruff
To use the system Python environment by default, set the UV_SYSTEM_PYTHON variable:

Dockerfile

ENV UV_SYSTEM_PYTHON=1
Alternatively, a virtual environment can be created and activated:

Dockerfile

RUN uv venv /opt/venv
# Use the virtual environment automatically
ENV VIRTUAL_ENV=/opt/venv
# Place entry points in the environment at the front of the path
ENV PATH="/opt/venv/bin:$PATH"
When using a virtual environment, the --system flag should be omitted from uv invocations:

Dockerfile

RUN uv pip install ruff
Installing requirements
To install requirements files, copy them into the container:

Dockerfile

COPY requirements.txt .
RUN uv pip install -r requirements.txt
Installing a project
When installing a project alongside requirements, it is best practice to separate copying the requirements from the rest of the source code. This allows the dependencies of the project (which do not change often) to be cached separately from the project itself (which changes very frequently).

Dockerfile

COPY pyproject.toml .
RUN uv pip install -r pyproject.toml
COPY . .
RUN uv pip install -e .
Verifying image provenance
The Docker images are signed during the build process to provide proof of their origin. These attestations can be used to verify that an image was produced from an official channel.

For example, you can verify the attestations with the GitHub CLI tool gh:


gh attestation verify --owner astral-sh oci://ghcr.io/astral-sh/uv:latest



This tells you that the specific Docker image was built by the official uv GitHub release workflow and hasn't been tampered with since.

GitHub attestations build on the sigstore.dev infrastructure. As such you can also use the cosign command to verify the attestation blob against the (multi-platform) manifest for uv:


REPO=astral-sh/uv
gh attestation download --repo $REPO oci://ghcr.io/${REPO}:latest




docker buildx imagetools inspect ghcr.io/${REPO}:latest --format "{{json .Manifest}}" > manifest.json
cosign verify-blob-attestation \
    --new-bundle-format \
    --bundle "$(jq -r .digest manifest.json).jsonl"  \
    --certificate-oidc-issuer="https://token.actions.githubusercontent.com" \
    --certificate-identity-regexp="^https://github\.com/${REPO}/.*" \
    <(jq -j '.|del(.digest,.size)' manifest.json)

Tip

These examples use latest, but best practice is to verify the attestation for a specific version tag, e.g., ghcr.io/astral-sh/uv:0.11.29, or (even better) the specific image digest, such as ghcr.io/astral-sh/uv:0.5.27@sha256:5adf09a5a526f380237408032a9308000d14d5947eafa687ad6c6a2476787b4f.
