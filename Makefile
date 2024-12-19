#!/bin/bash
SHELL := /bin/bash
BASEDIR = $(shell pwd)

# params pass from cmd
APP_BRANCH = "main"
APP_ENV = "dev"
APP_KUBE_CONFIG = "mb-sz-test"

# params stable
APP_NAME=`cat package.json | grep name | head -1 | awk -F: '{ print $$2 }' | sed 's/[\",]//g' | tr -d '[[:space:]]'`
APP_VERSION=`cat package.json | grep version | head -1 | awk -F: '{ print $$2 }' | sed 's/[\",]//g' | tr -d '[[:space:]]'`
COMMIT_ID=`git rev-parse HEAD`
IMAGE_PREFIX="mb-hangzhou-registry.cn-hangzhou.cr.aliyuncs.com/makeblock/${APP_NAME}:v${APP_VERSION}"

.PHONY: build
build:
	IMAGE_NAME="${IMAGE_PREFIX}-${APP_BRANCH}"; \
	sh build/package/build.sh ${COMMIT_ID} $$IMAGE_NAME
build-main:
	make build APP_BRANCH=main
build-release:
	make build APP_BRANCH=release
build-prod:
	sh build/package/tag.sh ${IMAGE_PREFIX}
cleanup:
	sh scripts/cleanup.sh