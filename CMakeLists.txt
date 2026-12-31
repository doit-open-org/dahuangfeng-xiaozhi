# For more information about build system see
# https://docs.espressif.com/projects/esp-idf/en/latest/api-guides/build-system.html
# The following five lines of boilerplate have to be in your project's
# CMakeLists in this exact order for cmake to work correctly
cmake_minimum_required(VERSION 3.16)

set(PROJECT_VER "2.0.4")

# Add this line to disable the specific warning
add_compile_options(-Wno-missing-field-initializers)

if(OPENAI_LIVE)
    set(live_dir "${CMAKE_CURRENT_SOURCE_DIR}/.live")
    if(NOT EXISTS "${live_dir}/deps/mbedtls/CMakeLists.txt")
        message(FATAL_ERROR "请先执行 python scripts/prepare_live.py")
    endif()
    set(ENV{LIVE_PEER_DEPS_DIR} "${live_dir}/deps")
    set(EXTRA_COMPONENT_DIRS "${live_dir}/sdk/components" "${live_dir}/deps/mbedtls")
endif()

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(xiaozhi)

if(OPENAI_LIVE)
    # 两个 Opus 版本的私有函数同名但参数不同，Live 必须使用 esp_audio_codec 自带的实现。
    idf_component_get_property(opus 78__esp-opus COMPONENT_LIB)
    get_target_property(opus_sources ${opus} SOURCES)
    list(FILTER opus_sources INCLUDE REGEX "silk/resampler.*[.]c$")
    set_property(TARGET ${opus} PROPERTY SOURCES "${opus_sources}")

    # 本地重采样器的状态结构来自 78 的头文件，隔离其符号以免与 SDK 内部的 SILK 混用。
    idf_component_get_property(wrapper 78__esp-opus-encoder COMPONENT_LIB)
    foreach(symbol IN ITEMS
            silk_resampler silk_resampler_init silk_resampler_down2 silk_resampler_down2_3
            silk_resampler_frac_FIR_12 silk_resampler_private_AR2 silk_resampler_private_IIR_FIR
            silk_resampler_private_down_FIR silk_resampler_private_up2_HQ silk_resampler_private_up2_HQ_wrapper
            silk_Resampler_1_2_COEFS silk_Resampler_1_3_COEFS silk_Resampler_1_4_COEFS
            silk_Resampler_1_6_COEFS silk_Resampler_2_3_COEFS silk_Resampler_2_3_COEFS_LQ
            silk_Resampler_3_4_COEFS)
        target_compile_definitions(${opus} PRIVATE "${symbol}=mz33_${symbol}")
        target_compile_definitions(${wrapper} PRIVATE "${symbol}=mz33_${symbol}")
    endforeach()
endif()
