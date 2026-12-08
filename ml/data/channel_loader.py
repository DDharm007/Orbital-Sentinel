from ml.data.dataset_loader import ChannelData, TelemanomDataset


def load_channel(root: str, channel_id: str) -> ChannelData:
    return TelemanomDataset(root).load_channel(channel_id)
