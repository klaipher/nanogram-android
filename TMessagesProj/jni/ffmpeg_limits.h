#ifndef FFMPEG_LIMITS_H
#define FFMPEG_LIMITS_H

#include <stdint.h>

extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
}

// Stricter checks of video files: the picture size every decoder here accepts is limited.

// 8192 x 4352: the largest picture of any H.264, HEVC and AV1 level.
static const int64_t kMaxProbePixels = 8192 * 4352;

// What a decoder of ours may be asked for: 4096 x 4096 as on iOS, except that phones record H.264 and HEVC in 8K, and
// their thumbnails and seek previews are decoded here.
static inline int64_t maxDecodePixels(enum AVCodecID codec) {
    return codec == AV_CODEC_ID_H264 || codec == AV_CODEC_ID_HEVC ? kMaxProbePixels : 4096 * 4096;
}

// avformat_find_stream_info with the same kind of limit for the decoders it opens itself.
// A larger video keeps no size (0 x 0) and is not decoded.
static inline int findStreamInfoLimited(AVFormatContext *context) {
    const unsigned int count = context->nb_streams;
    if (count == 0) {
        return avformat_find_stream_info(context, nullptr);
    }
    AVDictionary **options = (AVDictionary **) av_calloc(count, sizeof(AVDictionary *));
    if (options == nullptr) {
        return AVERROR(ENOMEM);
    }
    for (unsigned int i = 0; i < count; i++) {
        av_dict_set_int(&options[i], "max_pixels", kMaxProbePixels, 0);
    }
    const int result = avformat_find_stream_info(context, options);
    for (unsigned int i = 0; i < count; i++) {
        av_dict_free(&options[i]);
    }
    av_free(options);
    return result;
}

#endif
