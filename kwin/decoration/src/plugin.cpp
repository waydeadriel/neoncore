#include "decoration.h"

#include <KPluginFactory>

K_PLUGIN_FACTORY_WITH_JSON(NeonCoreDecorationFactory, "neoncore.json", registerPlugin<NeonCore::Decoration>();)

#include "plugin.moc"
