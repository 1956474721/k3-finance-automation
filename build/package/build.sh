#!/bin/bash
set -e
#shell_dir=$(dirname $0)
#cd ${shell_dir}

# check params
if [[ ! $1 ]]; then
    echo "api version is null"; exit 1;
else
    echo "api version: $1"
fi

if [[ ! $2 ]]; then
    echo "image tag is null"; exit 1;
else
    echo "image tag: $2"
fi

# build image
docker build --build-arg tmp_api_version=$1 -t $2 -f Dockerfile .

## docker push
docker push $2
