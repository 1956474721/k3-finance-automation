#!/bin/bash
set -e
shell_dir=$(dirname $0)
cd ${shell_dir}

# check params
if [[ ! $1 ]]; then
    echo "image prefix is null"; exit 1;
else
    echo "image prefix: $2"
fi

IMAGE_TAG="$1"-release
IMAGE_PROD_TAG="$1"-prod

# pull image tag
docker pull "$IMAGE_TAG"
# build image tag
docker tag "$IMAGE_TAG" "$IMAGE_PROD_TAG"
# pull image tag
docker push "$IMAGE_PROD_TAG"